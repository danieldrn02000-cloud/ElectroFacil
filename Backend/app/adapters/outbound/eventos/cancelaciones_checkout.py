import asyncio
import logging
from datetime import datetime, timedelta, timezone
from sqlalchemy import func, or_
from app.infrastructure.database.database import SessionLocal
from app.infrastructure.database import models as m
from app.adapters.outbound.pagos.postgres_checkout import PostgresCheckout
from app.adapters.outbound.pagos.agenda_checkout import registrar_fallo_cancelacion, utc


def procesar_cancelaciones():
    """Procesar solo vencidas y devolver la siguiente fecha, sin mantener transacciones al esperar."""
    with SessionLocal() as db:
        tabla = m.IntentoCheckoutModel
        ahora = datetime.now(timezone.utc)
        ids = [x[0] for x in db.query(tabla.id).filter(tabla.estado == 'cancelando',
            or_(tabla.proxima_revision_en.is_(None), tabla.proxima_revision_en <= ahora))
            .order_by(tabla.proxima_revision_en, tabla.id).limit(100).all()]
        db.rollback()
        for id in ids:
            try:
                PostgresCheckout(db).reconciliar_cancelacion(id)
            except Exception as error:
                registrar_fallo_cancelacion(db, id, error)
            finally:
                db.rollback()
        # NULL solo para registros anteriores a la migración o cambios manuales.
        pendiente = db.query(tabla.id).filter_by(estado='cancelando').filter(tabla.proxima_revision_en.is_(None)).first()
        siguiente = ahora if pendiente else db.query(func.min(tabla.proxima_revision_en)).filter_by(estado='cancelando').scalar()
        return utc(siguiente) if siguiente else None


async def ciclo_cancelaciones(cambios, lista):
    # LISTEN debe estar activo antes de recuperar la agenda; evita perder cambios en el arranque.
    await lista.wait()
    while True:
        cambios.clear()
        try:
            siguiente = await asyncio.to_thread(procesar_cancelaciones)
        except Exception:
            logging.getLogger('electrofacil.checkout').exception('No se pudo recuperar la agenda de cancelaciones.')
            siguiente = datetime.now(timezone.utc) + timedelta(seconds=30)
        if cambios.is_set(): continue
        if siguiente is None:
            await cambios.wait()
        else:
            segundos = max(0, (siguiente - datetime.now(timezone.utc)).total_seconds())
            try: await asyncio.wait_for(cambios.wait(), timeout=segundos)
            except asyncio.TimeoutError: pass
