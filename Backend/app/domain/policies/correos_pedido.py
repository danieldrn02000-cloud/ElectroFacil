from datetime import timedelta
from decimal import Decimal
from app.domain.policies.formato_fecha import formatear_fecha


def agregar_productos_al_correo(texto, productos):
    lineas = []
    for nombre, cantidad, precio_unitario in productos:
        nombre = ' '.join(nombre.split())
        subtotal = Decimal(precio_unitario) * cantidad
        lineas.append(f'- {nombre} | Cantidad: {cantidad} | Subtotal: ${subtotal:.2f} MXN')
    if not lineas:
        return texto
    return '\n'.join([texto, '', 'Productos del pedido:', *lineas])


# Cada preparación tiene su propia secuencia; los plazos reales prevalecen sobre textos genéricos.
def recordatorios_programados(p):
    # Solo las preparaciones activas tienen una secuencia de recordatorios.
    if not p.listo_en or p.estado_pedido not in {'listo', 'prorroga'} or p.entregado_en or p.cancelado_en:
        return []
    
    if not p.limite_retiro or not p.limite_prorroga:
        return []

    # Fechas reales de recolección en la zona de la tienda.
    fecha = formatear_fecha(p.limite_prorroga)
    retiro = formatear_fecha(p.limite_retiro)
    
    return [
        ('listo', p.listo_en, '¡Tu pedido está listo!', f'Recuerda traer tu código QR o tu código de recolección. Tu fecha límite para recogerlo es el {fecha}. ¡Te esperamos!'),
        ('hora', p.listo_en + timedelta(hours=1), 'Recordatorio: ¡Tu pedido te está esperando!', f'Tu límite de recolección es el {retiro}'),
        ('prorroga', max(p.listo_en + timedelta(hours=24), p.limite_retiro), 'Recordatorio: ¡Tu pedido está en tiempo de prórroga!', f'Tienes hasta el {fecha} para recoger tu pedido, antes de ser cancelado automáticamente.'),
        ('final', p.limite_prorroga - timedelta(hours=2), '¡Faltan dos horas para que tu pedido se cancele!', '¡Pasa a recoger tu pedido antes de que se cancele automáticamente! ¡Apúrate!'),
    ]


def avisos_correo(p, ahora):
    if not p.limite_prorroga or ahora >= p.limite_prorroga:
        return []
    opciones = recordatorios_programados(p)
    # Después de una caída, enviar solo el recordatorio más reciente; no acumular mensajes obsoletos.
    vencidos = [a for a in opciones if a[1] <= ahora]
    return vencidos[-1:] if vencidos else []


def siguiente_recordatorio(p, ahora):
    return min((fecha for _, fecha, _, _ in recordatorios_programados(p)
                if ahora < fecha < p.limite_prorroga), default=None)
