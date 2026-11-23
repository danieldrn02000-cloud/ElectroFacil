from datetime import datetime, timezone
from app.domain.policies.franja_revision import ultima_revision, proxima_revision


def siguiente_vencimiento(pedido):
    if pedido.estado_pedido not in {'pendiente', 'listo', 'prorroga'} or pedido.entregado_en or pedido.cancelado_en or not pedido.fecha_programada:
        return None
    fechas = [pedido.limite_prorroga]
    if pedido.estado_pedido != 'prorroga': fechas.append(pedido.limite_retiro)
    fechas = [f.replace(tzinfo=timezone.utc) if f.tzinfo is None else f for f in fechas if f]
    if not fechas: return None
    fecha = min(fechas)
    corte = ultima_revision(fecha)
    return corte if corte == fecha else proxima_revision(fecha)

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
