from datetime import timedelta
from zoneinfo import ZoneInfo

# Cada preparación tiene su propia secuencia; los plazos reales prevalecen sobre textos genéricos.
def avisos_correo(p, ahora):
    #se recibe p y ahora, si el pedido no esta listo o en prorroga se regorna
    if not p.listo_en or p.estado_pedido not in {'listo', 'prorroga'} or p.entregado_en or p.cancelado_en:
        return []
    
    if not p.limite_retiro or not p.limite_prorroga or ahora >= p.limite_prorroga:
        return []

    #formateo de fehcas
    fecha = p.limite_prorroga.astimezone(ZoneInfo('America/Mexico_City')).strftime('%d/%m/%Y %H:%M')
    retiro = p.limite_retiro.astimezone(ZoneInfo('America/Mexico_City')).strftime('%d/%m/%Y %H:%M')
    
    opciones = [
        ('listo', p.listo_en, '¡Tu pedido está listo!', f'Recuerda traer tu código QR o tu código de recolección. Tu fecha límite para recogerlo es el {fecha}. ¡Te esperamos!'),
        ('hora', p.listo_en + timedelta(hours=1), 'Recordatorio: ¡Tu pedido te está esperando!', f'Tu límite de recolección es el {retiro} (hora de Ciudad de México).'),
        ('prorroga', max(p.listo_en + timedelta(hours=24), p.limite_retiro), 'Recordatorio: ¡Tu pedido está en tiempo de prórroga!', f'Tienes hasta el {fecha} para recoger tu pedido, antes de ser cancelado automáticamente.'),
        ('final', p.limite_prorroga - timedelta(hours=2), '¡Faltan dos horas para que tu pedido se cancele!', '¡Pasa a recoger tu pedido antes de que se cancele automáticamente! ¡Apúrate!'),
    ]
    
    # Después de una caída, enviar solo el recordatorio más reciente; no acumular mensajes obsoletos.
    vencidos = [a for a in opciones if a[1] <= ahora]
    return vencidos[-1:] if vencidos else []
