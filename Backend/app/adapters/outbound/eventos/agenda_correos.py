from datetime import datetime, timedelta, timezone
from sqlalchemy import or_
from app.infrastructure.database import models as m
from app.adapters.outbound.eventos.reloj_agenda import utc

TIPOS_CORREO = ('pedido_creado', 'pedido_recordatorio', 'reembolso_decision', 'pago_aprobado')


def pendientes(ahora):
    n = m.NotificacionModel
    return (n.estado.in_(['pendiente', 'fallido']), n.intentos < 5,
            or_(n.proximo_intento_en.is_(None), n.proximo_intento_en <= ahora))


def corresponde(n, ahora):
    return (n.estado in {'pendiente', 'fallido'} and n.intentos < 5
            and (n.proximo_intento_en is None or utc(n.proximo_intento_en) <= ahora))


def finalizar_intento(n, ahora):
    n.proximo_intento_en = (ahora + timedelta(seconds=min(60 * 2 ** (n.intentos - 1), 900))
                           if n.estado == 'fallido' and n.intentos < 5 else None)


def siguiente_correo(db, ahora=None):
    ahora = ahora or datetime.now(timezone.utc)
    n = m.NotificacionModel
    
    filtro = (n.tipo.in_(TIPOS_CORREO), n.estado.in_(['pendiente', 'fallido']), n.intentos < 5)
    
    if db.query(n.id).filter(*filtro, n.proximo_intento_en.is_(None)).first(): return ahora
    fila = db.query(n.proximo_intento_en).filter(*filtro, n.proximo_intento_en.is_not(None)).order_by(n.proximo_intento_en).first()
    return utc(fila[0]) if fila else None
