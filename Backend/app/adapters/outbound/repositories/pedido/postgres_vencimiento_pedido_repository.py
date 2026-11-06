from sqlalchemy import and_, or_
from app.domain.ports.pedido.vencimiento_pedido_repository import VencimientoPedidoRepository
from app.domain.policies.vencimiento_pedido import estado_por_vencimiento
from app.adapters.outbound.eventos.postgres_notificaciones import notificar_pedidos
from app.infrastructure.database import models as m

# Cada pedido confirma por separado. Se bloquean pedido, productos por ID y franja.
class PostgresVencimientoPedidoRepository(VencimientoPedidoRepository):
    def __init__(self, db): self.db = db

    def procesar(self, ahora):
        filtro = and_(m.OrdenPedidoModel.estado_pedido.in_(['pendiente','listo','prorroga']),
            m.OrdenPedidoModel.fecha_programada.is_not(None), m.OrdenPedidoModel.entregado_en.is_(None),
            m.OrdenPedidoModel.cancelado_en.is_(None), or_(m.OrdenPedidoModel.limite_prorroga <= ahora,
                and_(m.OrdenPedidoModel.estado_pedido != 'prorroga', m.OrdenPedidoModel.limite_retiro <= ahora)))
        ids = [fila[0] for fila in self.db.query(m.OrdenPedidoModel.id).filter(filtro).order_by(m.OrdenPedidoModel.id).with_for_update(skip_locked=True).limit(100).all()]
        resultado = {'actualizados': 0, 'errores': [], 'consultados': len(ids)}
        for id in ids:
            try:
                pedido = self.db.query(m.OrdenPedidoModel).filter_by(id=id).populate_existing().with_for_update(skip_locked=True).one_or_none()
                destino = estado_por_vencimiento(pedido, ahora) if pedido else None
                if not destino:
                    self.db.rollback(); continue
                if destino == 'cancelado':
                    self._liberar(pedido, ahora)
                    pedido.cancelado_en = ahora
                    pedido.motivo_cancelacion = 'Venció el límite de prórroga para recoger el pedido.'
                    if pedido.estado_pago == 'finalizado': pedido.estado_pago = 'reembolso pendiente'
                pedido.estado_pedido = destino
                self.db.add(m.HistorialPedidoModel(orden_pedido_id=pedido.id, usuario_id=None,
                    tipo_evento=f'{destino}_por_vencimiento', clave_evento=f'vencimiento:{pedido.id}:{destino}', creado_en=ahora, activo=True))
                self.db.flush()
                notificar_pedidos(self.db, registro=pedido.registro_usuario)
                self.db.commit()
                resultado['actualizados'] += 1
            except Exception:
                self.db.rollback()
                resultado['errores'].append(id)
        return resultado

    def _liberar(self, pedido, ahora):
        detalles = self.db.query(m.DetallePedidoModel).filter_by(orden_pedido_id=pedido.id, activo=True).all()
        cantidades = {}
        for d in detalles: cantidades[d.producto_id] = cantidades.get(d.producto_id, 0) + d.cantidad
        productos = self.db.query(m.ProductoModel).filter(m.ProductoModel.id.in_(cantidades)).order_by(m.ProductoModel.id).populate_existing().with_for_update().all()
        if len(productos) != len(cantidades): raise ValueError('Hay productos no disponibles en la reserva.')
        for p in productos:
            cantidad = cantidades[p.id]
            if p.stock_reservado < cantidad: raise ValueError('Reserva inconsistente; requiere revisión del personal.')
            p.stock_reservado -= cantidad
            p.stock_disponible = p.stock_fisico - p.stock_reservado
            self.db.add(m.MovimientoInventarioModel(producto_id=p.id, pedido_id=pedido.id,
                responsable_registro=None, tipo='liberacion_vencimiento', delta_fisico=0, delta_reservado=-cantidad,
                motivo='Reserva liberada al vencer el pedido.', clave_operacion=f'liberacion-vencimiento:{pedido.id}:{p.id}', creado_en=ahora))
        if pedido.franja_id:
            franja = self.db.query(m.FranjaRecoleccionModel).filter_by(id=pedido.franja_id).populate_existing().with_for_update().one()
            if franja.cupo <= 0: raise ValueError('Cupo inconsistente; requiere revisión del personal.')
            franja.cupo -= 1
