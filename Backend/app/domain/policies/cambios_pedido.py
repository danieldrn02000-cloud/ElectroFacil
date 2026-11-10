# Restricciones compartidas por la entrada HTTP y la transacción con el pedido bloqueado.
def validar_reprogramacion(pedido, ahora):
    if pedido.estado_pedido not in {'pendiente', 'listo', 'prorroga'} or pedido.entregado_en or pedido.cancelado_en:
        raise ValueError('Solo puedes reprogramar un pedido pendiente, listo o en prorroga')
    
    if not pedido.fecha_programada:
        raise ValueError('Este pedido no tiene recolección programada.')
    
    if pedido.limite_prorroga and ahora >= pedido.limite_prorroga:
        raise ValueError('El plazo de recolección ya venció.')
