import logging
from datetime import datetime, timezone
from app.infrastructure.database.database import SessionLocal
from app.infrastructure.database import models as m
from app.adapters.outbound.miscelaneos.correo_resend import CorreoResend

from app.adapters.outbound.eventos.agenda_correos import pendientes, corresponde, finalizar_intento

logger = logging.getLogger(__name__)


def encolar_pago_aprobado(db, intento, pago):
    clave=f'correo-pago-aprobado:{pago["id"]}'
    if db.query(m.NotificacionModel.id).filter_by(clave_evento=clave).first():
        return
    usuario=db.get(m.UsuarioModel, intento.registro)
    cantidad=sum(item['cantidad'] for item in intento.items)
    monto=f'{intento.total:.2f}'
    texto=(f'¡Tu pago en línea ha sido aprobado!\n\nMonto pagado: ${monto} MXN.\n'
           f'Cantidad de componentes solicitados: {cantidad}.\n\n'
           'Puedes consultar el estado de tu pedido en ElectroFacil. ¡Gracias por tu compra!')
    db.add(m.NotificacionModel(usuario_registro=intento.registro, tipo='pago_aprobado',
        destinatario=usuario.correo, clave_evento=clave, estado='pendiente', intentos=0,
        contexto={'asunto':'¡Tu pago en línea fue aprobado!', 'texto':texto,
                  'importe':monto, 'cantidad':cantidad, 'intento':intento.id}))
    db.flush()


def procesar_correos_pagos(crear_sesion=SessionLocal, correo=None, ahora=None):
    ahora=ahora or datetime.now(timezone.utc)
    correo=correo or CorreoResend()
    with crear_sesion() as db:
        ids=[fila[0] for fila in db.query(m.NotificacionModel.id).filter(
            m.NotificacionModel.tipo=='pago_aprobado', *pendientes(ahora)).order_by(m.NotificacionModel.id).limit(100).all()]
        db.rollback()
        for id in ids:
            try:
                aviso=db.query(m.NotificacionModel).filter_by(id=id).populate_existing().with_for_update(skip_locked=True).one_or_none()
                if not aviso or not corresponde(aviso, ahora):
                    db.rollback(); continue
                aviso.intentos+=1; aviso.ultimo_intento_en=ahora
                try:
                    correo.enviar_pedido(aviso.destinatario, aviso.contexto['asunto'], aviso.contexto['texto'], aviso.clave_evento)
                    aviso.estado='enviado'; aviso.enviado_en=aviso.ultimo_intento_en; aviso.error=None
                except Exception as error:
                    aviso.estado='fallido'; aviso.error=f'El proveedor no aceptó el correo ({type(error).__name__}).'
                    logger.warning('Correo de pago: notificación=%s intento=%s error=%s', aviso.id, aviso.intentos, type(error).__name__)
                finalizar_intento(aviso, ahora)
                db.commit()
            except Exception as error:
                db.rollback()
                logger.warning('No se pudo procesar el correo de pago %s: %s', id, type(error).__name__)
                raise
