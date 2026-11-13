import asyncio
import logging
from app.infrastructure.database.database import SessionLocal
from app.infrastructure.database import models as m
from app.adapters.outbound.pagos.postgres_checkout import PostgresCheckout
from app.domain.policies.error_checkout import ErrorCheckout

# Retomar cancelaciones tras reiniciar o cerrar el navegador; cada intento confirma por separado.
def procesar_cancelaciones():
    with SessionLocal() as db:
        ids=[x[0] for x in db.query(m.IntentoCheckoutModel.id).filter_by(estado='cancelando').limit(100).all()]
        db.rollback()
        for id in ids:
            try: PostgresCheckout(db).reconciliar_cancelacion(id)
            except ErrorCheckout as error:
                db.rollback() # El adaptador ya registró un diagnóstico filtrado.
                if not error.reintentable:
                    # No repetir indefinidamente una discrepancia o una configuración inválida.
                    db.query(m.IntentoCheckoutModel).filter_by(id=id,estado='cancelando').update({'estado':'revision'},synchronize_session=False)
                    db.commit()
            except Exception:
                db.rollback();logging.getLogger('electrofacil.checkout').error('No se pudo conciliar cancelación de intento %s; se conservan reservas.',id)

async def ciclo_cancelaciones():
    while True:
        try: await asyncio.to_thread(procesar_cancelaciones)
        except Exception: logging.getLogger('electrofacil.checkout').error('No se pudieron revisar cancelaciones de checkout.')
        await asyncio.sleep(15)
