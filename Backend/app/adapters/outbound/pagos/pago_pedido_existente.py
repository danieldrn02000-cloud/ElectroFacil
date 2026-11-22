import os
from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid4

from app.infrastructure.database import models as m
from app.adapters.outbound.eventos.postgres_notificaciones import notificar_pedidos
from app.adapters.outbound.pagos.diagnostico import fallo
from app.adapters.outbound.pagos.historial_checkout import registrar_inicio


def verificar_sin_pago_en_curso(db, pedido):
    #se obtiene intento que coincida con el pedido y el estado es cancelado
    intento = db.query(m.IntentoCheckoutModel).filter_by(pedido_objetivo_id=pedido.id, pedido_id=None).filter(
        m.IntentoCheckoutModel.estado != 'cancelado').first()
    if intento:
        raise ValueError('Hay un pago en línea en curso para este pedido. Consulta o cancela el intento antes de continuar.')


class PagoPedidoExistente:
    def iniciar_pedido(self, actor, pedido_id):
        #obtiene usuario y verifica que sea cliente
        usuario = self.carritos._usuario(actor)
        if usuario.rol != 'cliente':
            raise PermissionError('Se requiere una cuenta de cliente.')

        #se obtienen el pedido que coincida con el id de pedido y con el usaurio y se bloquea el registro
        pedido = self.db.query(m.OrdenPedidoModel).filter_by(id=pedido_id,
                registro_usuario=actor.registro).populate_existing().with_for_update().one_or_none()
        if not pedido:
            raise LookupError('Pedido no encontrado.')

        #filtro de pagos no pendientes o listos
        if (pedido.estado_pedido not in {'pendiente', 'listo'} or pedido.entregado_en or pedido.cancelado_en
                or pedido.metodo_pago != 'fisico' or pedido.estado_pago not in {'pendiente', 'rechazado'}):
            raise ValueError('Solo puedes pagar en línea un pedido pendiente o listo que aún no esté pagado.')

        #filtro de limite de prorroga
        if pedido.limite_prorroga and datetime.now(timezone.utc) >= pedido.limite_prorroga:
            raise ValueError('El plazo de recolección ya venció.')
        
        #obtienen intento que coincida con el del pedido y que su estado no sea cancelado
        intento = self.db.query(m.IntentoCheckoutModel).filter_by(pedido_objetivo_id=pedido.id, pedido_id=None).filter(
            m.IntentoCheckoutModel.estado != 'cancelado').one_or_none()
        
        #si no hay intento, se crea uno
        if not intento:
            #se obtienen los detalles del pedido y se ordenan por id
            detalles = self.db.query(m.DetallePedidoModel).filter_by(orden_pedido_id=pedido.id, 
                                                    activo=True).order_by(m.DetallePedidoModel.id).all()
            
            #Revisa que coincida la suma con el total  
            if not detalles or sum((d.precio_unitario*d.cantidad for d in detalles), Decimal('0')) != pedido.total:
                raise ValueError('El importe del pedido requiere revisión del personal.')
            
            #se configura un nuevo intento con usuario, id del carrito, id de la franja, fecha programada, total y los items 
            intento = m.IntentoCheckoutModel(id=str(uuid4()), registro=actor.registro, carrito_id=pedido.carrito_id,
                franja_id=pedido.franja_id, fecha_programada=pedido.fecha_programada, total=pedido.total,
                pedido_objetivo_id=pedido.id, estado='pendiente', items=[{'producto_id':d.producto_id,
                'nombre':d.nombre_producto, 'cantidad':d.cantidad, 'precio':str(d.precio_unitario)} for d in detalles])
            
            #se añade a la sesion de BD y se ejecutan los cambios
            self.db.add(intento)
            self.db.flush()
            registrar_inicio(self.db, intento)
            # El pedido ya tiene su inventario y su franja reservados; no reservar por segunda vez.
            self.db.commit()

        #si el intento esta cancelado o en revision se retorna repuesta publica
        if intento.estado in {'cancelando', 'revision'}:
            return self.publico(intento)
        
        if not intento.checkout_url:
            resultado = self.mp.crear(intento, usuario.correo)
            intento.preference_id = resultado['id']; intento.checkout_url = resultado['init_point']
            
            self.db.commit()
        return self.publico(intento)

    def _confirmar_pedido_existente(self, intento, pago):
        #se obtiene el pedido del intento y se bloquea el registro
        pedido = self.db.query(m.OrdenPedidoModel).filter_by(id=intento.pedido_objetivo_id).populate_existing().with_for_update().one()

        #Revisa que el cambio de metodo cambió
        if (pedido.metodo_pago != 'fisico' or pedido.estado_pago not in {'pendiente', 'rechazado'}
                or pedido.entregado_en or pedido.cancelado_en or pedido.total != intento.total):
            intento.estado='revision'; intento.proxima_revision_en=None; intento.payment_id=str(pago['id']); self.db.commit()
            fallo('MP_ORDER_CHANGED', 'confirmar_pago', 'El pago recibido requiere revisión del personal porque el pedido cambió.')
            return

        pedido.metodo_pago='virtual'; pedido.estado_pago='finalizado'
        intento.pedido_id=pedido.id; intento.payment_id=str(pago['id']); intento.estado='aprobado'; intento.proxima_revision_en=None
        
        self._registrar_pago(pedido, intento, pago)
        self.db.add(m.HistorialPedidoModel(orden_pedido_id=pedido.id, usuario_id=intento.registro,
            tipo_evento='metodo_pago_en_linea', clave_evento=f'pago-en-linea:{intento.id}', activo=True))
        notificar_pedidos(self.db, registro=pedido.registro_usuario)
        self.db.commit()

    def cambiar_a_mostrador(self, actor, id):
        # Cerrar la pasarela y verificar todos los pagos antes de permitir un pedido físico.
        resultado = self.abandonar(actor, id, permitir_rechazados=True)

        #si el estado es falldio se cancelada
        if resultado['estado'] == 'fallido':
            resultado = self.cancelar(actor, id)
        
        if resultado['estado'] != 'cancelado':
            return resultado
        
        intento = self.db.get(m.IntentoCheckoutModel, id)
        if intento.pedido_objetivo_id:
            return {**resultado, 'pedido_mostrador_id':intento.pedido_objetivo_id}
        
        from app.adapters.outbound.repositories.pedido.postgres_flujo_pedido_repository import PostgresFlujoPedidoRepository
        from app.adapters.outbound.seguridad.credenciales_recoleccion import CredencialesRecoleccionSeguras
        repo = PostgresFlujoPedidoRepository(self.db, CredencialesRecoleccionSeguras(os.environ['REGISTRATION_CODE_SECRET']))
        vista = self.carritos.obtener(actor)
        
        if not vista['carrito'] or vista['carrito']['id'] != intento.carrito_id:
            anterior = self.db.query(m.OrdenPedidoModel).filter_by(carrito_id=intento.carrito_id, registro_usuario=actor.registro).one_or_none()
        
            if anterior and anterior.metodo_pago == 'fisico':
                return {**resultado, 'pedido_mostrador_id':anterior.id}
            raise ValueError('El carrito cambió. Vuelve al carrito y elige pagar en mostrador.')
        
        actual = sorted((x['producto_id'], x['cantidad'], Decimal(x['producto']['precio'])) for x in vista['items'])
        original = sorted((x['producto_id'], x['cantidad'], Decimal(x['precio'])) for x in intento.items)
        if actual != original:
            raise ValueError('El carrito o sus precios cambiaron. Vuelve al carrito para confirmar el nuevo resumen.')
        
        pedido = repo.crear(actor, intento.carrito_id, vista['revision'], intento.fecha_programada)
        return {**resultado, 'pedido_mostrador_id':pedido['id']}
