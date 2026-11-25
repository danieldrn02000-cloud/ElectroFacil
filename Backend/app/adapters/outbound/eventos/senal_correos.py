"""Despertar el correo tras el commit local, incluso si LISTEN está reconectando."""
import asyncio
from threading import Lock
from sqlalchemy import event, inspect
from sqlalchemy.orm import Session

#tipos de notificaciones que pueden despertar la agenda
_TIPOS = {'pedido_creado', 'pedido_recordatorio', 'reembolso_decision', 'pago_aprobado'} 
_destinos = set() #bucles asycion registrados para recibir la señal
_cerrojo = Lock()#protege el conjunto compartido entre hilos
_CLAVE = 'electrofacil_correo_pendiente' #marca dentro de la sesión sqlalchemy

#Este modulo añade una señal local inmediatat para procesar corresos después de confirmar una transacción
#Es complementaria a las notificaciones postgres pg_notify
#su proposito es permitir despertar el proceso de correos aunque: el receptor listren de postgres se haya desconectado temporalmente,
#el cambio ocurra dentro de python y no por un trigger SQL
# la notificación sql haya sido perdida durante una reconexión

#registra un evento asyncio que será desactivado cuando haya correo pendiente
def registrar_destino(cambios):
    destino = (asyncio.get_running_loop(), cambios) #esto evita llamar a bucles de eventos ya terminados
    with _cerrojo: _destinos.add(destino)

    #elimina el destino al cerrarse el servicio
    def retirar():
        with _cerrojo: _destinos.discard(destino)
    return retirar

#marcar una sesión
def marcar_correo(db):
    # También para INSERT del outbox mediante SQL, que no pasa por before_flush.
    db.info[_CLAVE] = True

#el listener revisa objetos nuevos, modificados o eliminados
@event.listens_for(Session, 'before_flush')
def detectar_correos(db, contexto, instancias):
    from app.infrastructure.database.models.miscelaneos.notificaciones_model import NotificacionModel
    #solo actua si son notificaciones y pertecenen a uno de los tipos adminitidos
    for objeto in db.new.union(db.dirty).union(db.deleted):
        if not isinstance(objeto, NotificacionModel) or objeto.tipo not in _TIPOS: continue
        #detecta cambios relevantes en estado, intentos y proxima intento en
        if objeto in db.new or objeto in db.deleted or any(inspect(objeto).attrs[campo].history.has_changes()
                for campo in ('estado', 'intentos', 'proximo_intento_en')):
            marcar_correo(db)
            return #la detección termina al encontrar el primer cambio relevante mediante return

#publicación tras el commit
@event.listens_for(Session, 'after_commit')
def publicar_correos(db):
    #comprueba que no sea una transacción anidada, que exista la marca_clave
    if db.in_nested_transaction() or not db.info.pop(_CLAVE, False): return
    with _cerrojo: destinos = tuple(_destinos)
    for bucle, cambios in destinos:
        try: bucle.call_soon_threadsafe(cambios.set) #invoca cambios.set de forma seguda desde otro hilo
        except RuntimeError: pass  # El proceso ya cerró su lifespan; el outbox sigue persistido.

#elimina la marca si no corresponde a una transacción anidada
@event.listens_for(Session, 'after_rollback')
def descartar_correos(db):
    if not db.in_nested_transaction(): db.info.pop(_CLAVE, None)
