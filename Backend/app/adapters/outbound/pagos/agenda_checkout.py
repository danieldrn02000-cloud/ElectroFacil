"""Plan persistente de conciliación; nunca liberar reservas por agotar reintentos."""
import logging
from datetime import datetime, timedelta, timezone

from app.infrastructure.database import models as m
from app.domain.policies.error_checkout import ErrorCheckout


def utc(fecha):
    return fecha.replace(tzinfo=timezone.utc) if fecha.tzinfo is None else fecha.astimezone(timezone.utc)


def registrar_fallo_cancelacion(db, id, error, intento=None):
    db.rollback()
    fila = db.get(m.IntentoCheckoutModel, id)
    if not fila: return
    # Mismo orden de bloqueo que los pagos: usuario antes de intento.
    db.query(m.UsuarioModel).filter_by(registro=fila.registro).with_for_update().one()
    fila = db.query(m.IntentoCheckoutModel).filter_by(id=id).populate_existing().with_for_update().one()
    ahora = datetime.now(timezone.utc)
    if fila.estado != 'cancelando':
        db.rollback()
        return
    # El adaptador puede haber persistido el fallo antes de llegar al trabajador.
    if intento is None and fila.proxima_revision_en and utc(fila.proxima_revision_en) > ahora:
        db.rollback()
        return
    fila.intentos_conciliacion = max(fila.intentos_conciliacion or 0, intento or (fila.intentos_conciliacion or 0) + 1)
    permanente = (isinstance(error, ErrorCheckout) and not error.reintentable) or isinstance(error, (ValueError, LookupError))
    if permanente:
        fila.estado = 'revision'
        fila.proxima_revision_en = None
    else:
        espera = min(15 * 2 ** min(fila.intentos_conciliacion - 1, 5), 300)
        fila.proxima_revision_en = ahora + timedelta(seconds=espera)
        if fila.cancelacion_solicitada_en:
            fila.proxima_revision_en = max(fila.proxima_revision_en, utc(fila.cancelacion_solicitada_en) + timedelta(seconds=60))
    logging.getLogger('electrofacil.checkout').warning(
        'Conciliación intento=%s estado=%s intento_numero=%s proxima_revision=%s error_tipo=%s',
        id, fila.estado, fila.intentos_conciliacion, fila.proxima_revision_en, type(error).__name__)
    db.commit()
