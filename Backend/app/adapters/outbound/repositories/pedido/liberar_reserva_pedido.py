from app.infrastructure.database import models as m

# Reservar no retiró unidades físicas: liberar conserva físico y recupera disponible y cupo.
def liberar_reserva(db, pedido, ahora, tipo='liberacion_vencimiento', motivo='Reserva liberada al vencer el pedido.', responsable=None):
    #se filtran detalles que del pedido
    detalles = db.query(m.DetallePedidoModel).filter_by(orden_pedido_id=pedido.id, activo=True).all()

    #se obtiene cantidades
    cantidades = {}
    for d in detalles: cantidades[d.producto_id] = cantidades.get(d.producto_id, 0) + d.cantidad
    productos = db.query(m.ProductoModel).filter(m.ProductoModel.id.in_(cantidades)).order_by(m.ProductoModel.id).populate_existing().with_for_update().all()
    
    if len(productos) != len(cantidades): raise ValueError('Hay productos no disponibles en la reserva.')
    #se recorre cada producto y se añade movimiento de inventario
    for producto in productos:
        cantidad = cantidades[producto.id]

        if producto.stock_reservado < cantidad: raise ValueError('Reserva inconsistente; requiere revisión del personal.')
        producto.stock_reservado -= cantidad
        producto.stock_disponible = producto.stock_fisico - producto.stock_reservado
        db.add(m.MovimientoInventarioModel(producto_id=producto.id, pedido_id=pedido.id,
            responsable_registro=responsable, tipo=tipo, delta_fisico=0, delta_reservado=-cantidad, motivo=motivo,
            clave_operacion=f"{tipo.replace('_', '-')}:{pedido.id}:{producto.id}", creado_en=ahora))
    if pedido.franja_id:
        franja = db.query(m.FranjaRecoleccionModel).filter_by(id=pedido.franja_id).populate_existing().with_for_update().one()
        
        if franja.cupo <= 0: raise ValueError('Cupo inconsistente; requiere revisión del personal.')
        franja.cupo -= 1
