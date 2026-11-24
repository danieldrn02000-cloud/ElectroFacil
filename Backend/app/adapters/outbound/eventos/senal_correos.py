"""Despertar el correo tras el commit local, incluso si LISTEN está reconectando."""
import asyncio
from threading import Lock
from sqlalchemy import event, inspect
from sqlalchemy.orm import Session

_TIPOS = {'pedido_creado', 'pedido_recordatorio', 'reembolso_decision', 'pago_aprobado'}
_destinos = set()
_cerrojo = Lock()
_CLAVE = 'electrofacil_correo_pendiente'


def registrar_destino(cambios):
    destino = (asyncio.get_running_loop(), cambios)
    with _cerrojo: _destinos.add(destino)
    def retirar():
        with _cerrojo: _destinos.discard(destino)
    return retirar


def marcar_correo(db):
    # También para INSERT del outbox mediante SQL, que no pasa por before_flush.
    db.info[_CLAVE] = True


@event.listens_for(Session, 'before_flush')
def detectar_correos(db, contexto, instancias):
    from app.infrastructure.database.models.miscelaneos.notificaciones_model import NotificacionModel
    for objeto in db.new.union(db.dirty).union(db.deleted):
        if not isinstance(objeto, NotificacionModel) or objeto.tipo not in _TIPOS: continue
        if objeto in db.new or objeto in db.deleted or any(inspect(objeto).attrs[campo].history.has_changes()
                for campo in ('estado', 'intentos', 'proximo_intento_en')):
            marcar_correo(db)
            return


@event.listens_for(Session, 'after_commit')
def publicar_correos(db):
    if db.in_nested_transaction() or not db.info.pop(_CLAVE, False): return
    with _cerrojo: destinos = tuple(_destinos)
    for bucle, cambios in destinos:
        try: bucle.call_soon_threadsafe(cambios.set)
        except RuntimeError: pass  # El proceso ya cerró su lifespan; el outbox sigue persistido.


@event.listens_for(Session, 'after_rollback')
def descartar_correos(db):
    if not db.in_nested_transaction(): db.info.pop(_CLAVE, None)
