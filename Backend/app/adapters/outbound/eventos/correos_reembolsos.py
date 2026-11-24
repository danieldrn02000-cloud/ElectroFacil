import logging
from datetime import datetime, timezone
from app.infrastructure.database.database import SessionLocal
from app.infrastructure.database import models as m
from app.adapters.outbound.miscelaneos.correo_resend import CorreoResend

from app.adapters.outbound.eventos.agenda_correos import pendientes, corresponde, finalizar_intento

logger = logging.getLogger(__name__)


# La decisión y su contenido son definitivos; la clave del proveedor evita repetir el correo.
def procesar_correos_reembolsos(crear_sesion=None, correo=None, ahora=None):
    crear_sesion = crear_sesion or SessionLocal
    ahora = ahora or datetime.now(timezone.utc)
    correo = correo or CorreoResend()

    with crear_sesion() as db:
        ids = [fila[0] for fila in db.query(m.NotificacionModel.id).filter(
            m.NotificacionModel.tipo == 'reembolso_decision',
            *pendientes(ahora)).order_by(m.NotificacionModel.id).limit(100).all()]
        db.rollback()
    
        for notificacion_id in ids:
            try:
                aviso = (db.query(m.NotificacionModel).filter_by(id=notificacion_id)
                         .populate_existing().with_for_update(skip_locked=True).one_or_none())
                # se permiten hasta 5 intentos de envio, y si no se hace el rollback
                if not aviso or not corresponde(aviso, ahora):
                    db.rollback()
                    continue
    
                aviso.intentos += 1
                aviso.ultimo_intento_en = ahora
                
                try:
                    correo.enviar_reembolso(aviso.destinatario, aviso.contexto['asunto'], aviso.contexto['texto'], aviso.clave_evento)
                    aviso.estado = 'enviado'
                    aviso.enviado_en = ahora
                    aviso.error = None
                
                except Exception as error:
                    aviso.estado = 'fallido'
                    aviso.error = f'El proveedor no aceptó el correo ({getattr(error, "codigo", type(error).__name__)}).'
                    logger.warning('Correo de reembolso: notificación=%s intento=%s error=%s', aviso.id, aviso.intentos, getattr(error, "codigo", type(error).__name__))
                finalizar_intento(aviso, ahora)
                db.commit()
            
            except Exception as error:
                db.rollback()
                logger.warning('No se pudo procesar la notificación de reembolso %s: %s', notificacion_id, getattr(error, "codigo", type(error).__name__))
                raise
