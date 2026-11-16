from datetime import datetime, timezone
from app.adapters.outbound.pagos.pago_pedido_existente import verificar_sin_pago_en_curso
from sqlalchemy import text

from app.domain.ports.pedido.cambios_pedido_repository import CambiosPedidoRepository
from app.domain.policies.cambios_pedido import validar_reprogramacion
from app.domain.policies.pedido_programado import validar_fecha
from app.infrastructure.database import models as m
from app.adapters.outbound.repositories.catalogo.postgres_carrito_actual_repository import PostgresCarritoActualRepository
from app.adapters.outbound.repositories.pedido.postgres_franja_recoleccion_repository import PostgresRepository as Franjas
from app.adapters.outbound.repositories.pedido.liberar_reserva_pedido import liberar_reserva
from app.adapters.outbound.eventos.postgres_notificaciones import registrar_aviso_pedido
from app.application.use_cases.pedido.franja_recoleccion_UC.ReservarFranja import ReservarFranja


# Usuario → pedido → inventario/agenda. Las señales y el historial confirman con los cambios.
class PostgresCambiosPedidoRepository(CambiosPedidoRepository):
    def __init__(self, db): self.db = db

    def _propio(self, actor, pedido_id):
        #se obtiene usuario y se verifica rol
        usuario = PostgresCarritoActualRepository(self.db)._usuario(actor)
        if usuario.rol != 'cliente': raise PermissionError('Esta operación corresponde al cliente propietario.')

        #se busca pedido
        pedido = self.db.query(m.OrdenPedidoModel).filter_by(id=pedido_id, registro_usuario=usuario.registro).populate_existing().with_for_update().one_or_none()
        if not pedido: raise LookupError('Pedido no encontrado.')
        return pedido

    def _aviso_cliente_visto(self, pedido):
        self.db.query(m.AvisoPedidoListoModel).filter_by(pedido_id=pedido.id).update({'visto': True}, synchronize_session=False)

    #se añade historial pedido
    def _historial(self, pedido, actor, tipo, ahora):
        self.db.add(m.HistorialPedidoModel(orden_pedido_id=pedido.id, usuario_id=actor.registro,
            tipo_evento=tipo, clave_evento=f'{pedido.id}:{tipo}', creado_en=ahora, activo=True))

    def _confirmar(self, pedido):
        resultado = {'id': pedido.id, 'estado_pedido': pedido.estado_pedido, 'fecha_programada': pedido.fecha_programada,
            'reprogramado_en': pedido.reprogramado_en}
        
        self.db.commit()
        return resultado

    def cancelar(self, actor, pedido_id):
        try:
            #se obtiene pedido y se verifica
            pedido = self._propio(actor, pedido_id)
            if pedido.estado_pedido == 'cancelado': return self._confirmar(pedido)
            verificar_sin_pago_en_curso(self.db, pedido)
            if pedido.estado_pedido not in {'pendiente', 'listo', 'prorroga'} or pedido.entregado_en or not pedido.fecha_programada:
                raise ValueError('No puedes cancelar un pedido que ya fue entregado.')

            #se reserva el stock reservado 
            ahora = datetime.now(timezone.utc)
            liberar_reserva(self.db, pedido, ahora, 'liberacion_cancelacion', 'Reserva liberada por cancelación del cliente.', actor.registro)

            #se cambia estado de pedido y se añade motivo de cancelacion
            pedido.estado_pedido = 'cancelado'; pedido.cancelado_en = ahora
            pedido.motivo_cancelacion = 'Cancelado por el cliente.'
            
            if pedido.estado_pago == 'finalizado': pedido.estado_pago = 'reembolso pendiente'
            pedido.token_recoleccion_hash = pedido.codigo_recoleccion_hash = pedido.recoleccion_cifrada = None
            pedido.intentos_recoleccion = 0; pedido.recoleccion_bloqueada_hasta = None
            
            self._aviso_cliente_visto(pedido)
            self._historial(pedido, actor, 'cancelado_por_cliente', ahora)
            registrar_aviso_pedido(self.db, pedido, 'cancelado')
            return self._confirmar(pedido)
        except Exception:
            self.db.rollback(); raise

    def reprogramar(self, actor, pedido_id, fecha):
        try:
            pedido = self._propio(actor, pedido_id)
            ahora = datetime.now(timezone.utc)
            verificar_sin_pago_en_curso(self.db, pedido)
            
            validar_reprogramacion(pedido, ahora)
            if pedido.reprogramado_en:
                if pedido.fecha_programada == fecha: return self._confirmar(pedido)
                raise ValueError('Solo puedes reprogramar este pedido una vez.')
            
            fecha = validar_fecha(fecha)
            if pedido.fecha_programada == fecha: raise ValueError('Elige una franja diferente a la actual.')
            
            # Evitar ciclos al intercambiar dos franjas; ReservarFranja mantiene el límite y crea la nueva si falta.
            self.db.execute(text('SELECT pg_advisory_xact_lock(-994812)'))
            nueva = ReservarFranja(Franjas(self.db, confirmar=False)).ejecutar(fecha)
            anterior = self.db.query(m.FranjaRecoleccionModel).filter_by(id=pedido.franja_id).populate_existing().with_for_update().one()
            
            if anterior.cupo <= 0: raise ValueError('Cupo inconsistente; requiere revisión del personal.')
            anterior.cupo -= 1
            pedido.franja_id = nueva.id; pedido.fecha_programada = fecha; pedido.reprogramado_en = ahora
            pedido.estado_pedido = 'pendiente'; pedido.listo_en = pedido.limite_retiro = pedido.limite_prorroga = None
            
            self.db.query(m.DetallePedidoModel).filter_by(orden_pedido_id=pedido.id, activo=True).update({'listo': False}, synchronize_session=False)
            self._aviso_cliente_visto(pedido)
            self._historial(pedido, actor, 'reprogramado_por_cliente', ahora)
            registrar_aviso_pedido(self.db, pedido, 'reprogramado')
            return self._confirmar(pedido)
        except Exception:
            self.db.rollback(); raise
