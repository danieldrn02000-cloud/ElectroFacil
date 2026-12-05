from datetime import datetime, timedelta, timezone
from hmac import compare_digest
import re

from sqlalchemy import func, or_

from app.adapters.outbound.eventos.postgres_notificaciones import notificar_pedidos
from app.adapters.outbound.pagos.pago_pedido_existente import verificar_sin_pago_en_curso
from app.adapters.outbound.repositories.catalogo.postgres_carrito_actual_repository import PostgresCarritoActualRepository
from app.domain.policies.codigo_reembolso import generar_codigo_reembolso
from app.domain.policies.elegibilidad_reembolso import espera_devolucion
from app.domain.policies.permisos_catalogo import autorizar_gestion_catalogo
from app.infrastructure.database import models as m


class PostgresDevolucionPedidoRepository:
    def __init__(self, db, cifrado):
        self.db = db
        self.cifrado = cifrado

    #obtiene el pedido y valida que el actor pueda gestionarlo
    def _pedido(self, actor, pedido_id, *, personal=False):
        usuario = PostgresCarritoActualRepository(self.db)._usuario(actor) #obtiene usuario 
        consulta = self.db.query(m.OrdenPedidoModel).filter_by(id=pedido_id)    # obtiene consulta
        #si es operacion de personal valida el rol
        if personal:
            autorizar_gestion_catalogo(usuario.rol)
        #si es cliente valida que sea el propietario del pedido
        elif usuario.rol == 'cliente':
            consulta = consulta.filter_by(registro_usuario=actor.registro)
        else:
            raise PermissionError('Solo el cliente propietario puede consultar el código de devolución.')

        #obtiene pedido
        pedido = consulta.populate_existing().with_for_update().one_or_none()
        if not pedido:
            raise LookupError('Pedido no encontrado.')
        return pedido

    #verificacion de importe
    def _importe_disponible(self, pedido):
        verificar_sin_pago_en_curso(self.db, pedido)
        #comprueba que el pago aplique
        if pedido.metodo_pago == 'virtual' and not self.db.query(m.PagoVirtualModel).filter_by(
            pedido_id=pedido.id, status='approved', importe=pedido.total
        ).first():
            raise ValueError('El pago original requiere revisión del personal.')

        # Las solicitudes históricas también se serializan con el bloqueo del pedido.
        historicos = self.db.query(m.ReembolsoModel).filter_by(pedido_id=pedido.id)
        if historicos.filter(or_(
            m.ReembolsoModel.estado_solicitud == 'pendiente',
            (m.ReembolsoModel.estado_solicitud == 'aprobado') & m.ReembolsoModel.finalizado.is_(False),
        )).first():
            raise ValueError('Este pedido tiene un reembolso abierto. Consulta su estado en Mis reembolsos.')
        # Se calcula el importe disponible para devolver, restando los reembolsos ya finalizados del total del pedido.
        reintegrado = historicos.filter_by(finalizado=True).with_entities(
            func.coalesce(func.sum(m.ReembolsoModel.importe), 0)
        ).scalar()
        importe = pedido.total - reintegrado
        if importe <= 0:
            raise ValueError('El pedido ya no tiene saldo disponible para devolver.')
        return importe

    def _historial(self, pedido, actor, evento):
        self.db.add(m.HistorialPedidoModel(
            orden_pedido_id=pedido.id, usuario_id=actor.registro, tipo_evento=evento,
            clave_evento=f'devolucion:{pedido.id}:{evento}', activo=True,
        ))
        notificar_pedidos(self.db, registro=pedido.registro_usuario)

    #Se obtiene el código de devolución descifrado y se valida que corresponda al pedido
    def _codigo(self, pedido):
        dato = self.cifrado.decrypt(pedido.devolucion_cifrada.encode()).decode()
        prefijo = f'{pedido.id}:'
        if not dato.startswith(prefijo):
            raise ValueError('El código guardado no corresponde a este pedido.')
        return dato.removeprefix(prefijo)

    #
    def solicitar(self, actor, pedido_id, *, crear):
        try:
            pedido = self._pedido(actor, pedido_id)
            if not espera_devolucion(pedido):
                raise ValueError('Este pedido no tiene una devolución en espera.')
            
            if not pedido.devolucion_cifrada:
                if not crear:
                    raise LookupError('Todavía no se ha generado un código de devolución.')
            
                pedido.importe_devolucion = self._importe_disponible(pedido)
                codigo = generar_codigo_reembolso()
                pedido.devolucion_cifrada = self.cifrado.encrypt(f'{pedido.id}:{codigo}'.encode()).decode()
                self._historial(pedido, actor, 'devolucion_solicitada')
            resultado = {'codigo': self._codigo(pedido), 'importe': str(pedido.importe_devolucion)}
            self.db.commit()
            return resultado
        except Exception:
            self.db.rollback()
            raise

    def finalizar(self, actor, pedido_id, codigo):
        try:
            pedido = self._pedido(actor, pedido_id, personal=True)
            
            if pedido.estado_pago == 'devolucion completada':
                raise ValueError('La devolución de este pedido ya fue registrada.')
            if not espera_devolucion(pedido) or not pedido.devolucion_cifrada:
                raise ValueError('El cliente debe generar el código de devolución desde su pedido.')
            if not re.fullmatch(r'[0-9]{6}', codigo):
                raise ValueError('Ingresa los seis dígitos del código de devolución.')

            ahora = datetime.now(timezone.utc)
            bloqueada = pedido.devolucion_bloqueada_hasta
            
            if bloqueada and ahora < bloqueada.replace(tzinfo=bloqueada.tzinfo or timezone.utc):
                raise ValueError('Demasiados intentos. Vuelve a intentar en unos minutos.')
            
            if bloqueada:
                pedido.intentos_devolucion = 0
                pedido.devolucion_bloqueada_hasta = None
            
            if not compare_digest(self._codigo(pedido), codigo):
                pedido.intentos_devolucion += 1
                if pedido.intentos_devolucion >= 10:
                    pedido.devolucion_bloqueada_hasta = ahora + timedelta(minutes=10)
                self.db.commit()
                raise ValueError('El código de devolución no es correcto.')

            if pedido.importe_devolucion != self._importe_disponible(pedido):
                raise ValueError('El saldo del pedido cambió. El personal debe revisar el importe antes de devolverlo.')
            
            pedido.estado_pago = 'devolucion completada'
            pedido.devuelto_en = ahora
            pedido.devolucion_cifrada = None
            pedido.intentos_devolucion = 0
            self._historial(pedido, actor, 'devolucion_completada')
            
            resultado = {'estado_pago': pedido.estado_pago, 'importe': str(pedido.importe_devolucion)}
            self.db.commit()
            return resultado
        except Exception:
            self.db.rollback()
            raise
