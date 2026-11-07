from datetime import datetime, timezone

# Los plazos son absolutos: si vencieron ambos durante una caída, cancelar directamente.
def estado_por_vencimiento(pedido, ahora):
    if pedido.estado_pedido not in {'pendiente', 'listo', 'prorroga'} or pedido.entregado_en or pedido.cancelado_en:
        return None
    
    if not pedido.fecha_programada:
        return None
    
    if pedido.limite_prorroga and ahora >= pedido.limite_prorroga:
        return 'cancelado'
    
    if pedido.limite_retiro and ahora >= pedido.limite_retiro and pedido.estado_pedido != 'prorroga':
        return 'prorroga'
    return None
