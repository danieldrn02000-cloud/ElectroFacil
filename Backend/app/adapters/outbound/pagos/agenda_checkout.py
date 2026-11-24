"""Plan persistente de conciliación; nunca liberar reservas por agotar reintentos."""
import logging
from datetime import datetime, timedelta, timezone

from app.infrastructure.database import models as m
from app.domain.policies.error_checkout import ErrorCheckout

#normalización de fechas a UTC.
def utc(fecha):
    return fecha.replace(tzinfo=timezone.utc) if fecha.tzinfo is None else fecha.astimezone(timezone.utc)

#Registra un fallo y programa el siguiente cambio:
def registrar_fallo_cancelacion(db, id, error, intento=None):
    db.rollback() # revierte trasancción actual, por si la operación que falló dejo tareas pendientes

    #Se busca el intento de checkout y si no existe termina
    fila = db.get(m.IntentoCheckoutModel, id)
    if not fila: return

    # Mismo orden de bloqueo que los pagos: usuario antes de intento, mientras actualiza los datos, ese bloqueo ayuda a evitar conflicos con otros procesos que bloquean esas filas
    db.query(m.UsuarioModel).filter_by(registro=fila.registro).with_for_update().one()
    fila = db.query(m.IntentoCheckoutModel).filter_by(id=id).populate_existing().with_for_update().one()
    ahora = datetime.now(timezone.utc)
    #si el intento ya no esta en estado cancelando entonces no hace nada
    if fila.estado != 'cancelando':
        db.rollback()
        return

    #Se evita procesar un fallo atrasado: si no se pasó intento y ya hay una revisión futura programa, descarta ese registro
    # El adaptador puede haber persistido el fallo antes de llegar al trabajador.
    if intento is None and fila.proxima_revision_en and utc(fila.proxima_revision_en) > ahora:
        db.rollback()
        return

    #actualiza el contador de intentos
    fila.intentos_conciliacion = max(fila.intentos_conciliacion or 0, intento or (fila.intentos_conciliacion or 0) + 1)
    permanente = (isinstance(error, ErrorCheckout) and not error.reintentable) or isinstance(error, (ValueError, LookupError))
    #requiere atención, no se programa otro intento automático
    if permanente:
        fila.estado = 'revision'
        fila.proxima_revision_en = None
    #si no se programa una revisión con espera creciente hasta 300 segundos
    else:
        espera = min(15 * 2 ** min(fila.intentos_conciliacion - 1, 5), 300)
        fila.proxima_revision_en = ahora + timedelta(seconds=espera)

        #si se solicitó cancelar, evita programar el reintento antes de que hayan pasado 60 segundos desde esa solicitud
        if fila.cancelacion_solicitada_en:
            fila.proxima_revision_en = max(fila.proxima_revision_en, utc(fila.cancelacion_solicitada_en) + timedelta(seconds=60))

    #registra el fallo en log y guarda los cambios
    logging.getLogger('electrofacil.checkout').warning(
        'Conciliación intento=%s estado=%s intento_numero=%s proxima_revision=%s error_tipo=%s',
        id, fila.estado, fila.intentos_conciliacion, fila.proxima_revision_en, type(error).__name__)
    db.commit()
