from sqlalchemy import text
from app.infrastructure.database import models as m
from app.adapters.outbound.eventos.postgres_notificaciones import notificar_pedidos


# Igual que pedidos: serializar publicación y commit impide saltar avisos concurrentes.
def registrar_aviso_reembolso(db, solicitud):
    db.execute(text('SELECT pg_advisory_xact_lock(-994811)'))
    aviso = m.AvisoReembolsoModel(reembolso_id=solicitud.id)
    db.add(aviso)
    db.flush()
    notificar_pedidos(db, 'nuevo', aviso.id, recurso='reembolsos')


def notificar_reembolsos(db):
    notificar_pedidos(db, recurso='reembolsos')
