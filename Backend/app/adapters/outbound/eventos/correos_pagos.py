import logging
from datetime import datetime, timezone
from app.infrastructure.database.database import SessionLocal
from app.infrastructure.database import models as m
from app.adapters.outbound.miscelaneos.correo_resend import CorreoResend

from app.adapters.outbound.eventos.agenda_correos import pendientes, corresponde, finalizar_intento
from app.domain.policies.correos_pedido import agregar_productos_al_correo

logger = logging.getLogger(__name__)
#PRIMERO SE ENCOLA Y LUEGO SE PROCESA
#recibe sesion, intento y pago
def encolar_pago_aprobado(db, intento, pago):
    #crea clave 
    clave=f'correo-pago-aprobado:{pago["id"]}'
    #filtra por registro y si coinciden las calves retorn
    if db.query(m.NotificacionModel.id).filter_by(clave_evento=clave).first():
        return

    #obtiene usuario, cantidad, monto y los adjunta en el texto
    usuario=db.get(m.UsuarioModel, intento.registro)
    cantidad=sum(item['cantidad'] for item in intento.items)
    monto=f'{intento.total:.2f}'
    texto=(f'¡Tu pago en línea ha sido aprobado!\n\nMonto pagado: ${monto} MXN.\n'
           f'Cantidad de componentes solicitados: {cantidad}.\n\n'
           'Puedes consultar el estado de tu pedido en ElectroFacil. ¡Gracias por tu compra!')

    #añade registro en la base de datos
    db.add(m.NotificacionModel(usuario_registro=intento.registro, tipo='pago_aprobado',
        destinatario=usuario.correo, clave_evento=clave, estado='pendiente', intentos=0,
        contexto={'asunto':'¡Tu pago en línea fue aprobado!', 'texto':texto,
                  'importe':monto, 'cantidad':cantidad, 'intento':intento.id}))
    db.flush()


def procesar_correos_pagos(crear_sesion=None, correo=None, ahora=None):
    crear_sesion = crear_sesion or SessionLocal
    #si no hay correo utiliza correoResend
    correo=correo or CorreoResend()
    ahora=ahora or datetime.now(timezone.utc)

    #busca ids por pago aprobado, con estado pendiente, fallido y menos de 5 intentos
    with crear_sesion() as db:
        ids=[fila[0] for fila in db.query(m.NotificacionModel.id).filter(
            m.NotificacionModel.tipo=='pago_aprobado', *pendientes(ahora)).order_by(m.NotificacionModel.id).limit(100).all()]
        db.rollback()
    
        for id in ids:
            try:
                #obtiene aviso en la tabla de notificacion que coincida con el id
                aviso=db.query(m.NotificacionModel).filter_by(id=id).populate_existing().with_for_update(skip_locked=True).one_or_none()
                if not aviso or not corresponde(aviso,ahora): #si ya esta enviado, no existe o tiene más de 5 intentos no ejecuta más
                    db.rollback(); continue

                if aviso.intentos == 0 and (intento_id := aviso.contexto.get('intento')):
                    intento = db.get(m.IntentoCheckoutModel, intento_id)
                    if intento:
                        productos = ((item['nombre'], item['cantidad'], item['precio']) for item in intento.items)
                        texto = agregar_productos_al_correo(aviso.contexto['texto'], productos)
                        aviso.contexto = {**aviso.contexto, 'texto': texto}

                #se suma un intento mas, y se registra la ultima fecha
                aviso.intentos+=1; aviso.ultimo_intento_en=ahora
                try:
                    #envia peddio
                    correo.enviar_pedido(aviso.destinatario, aviso.contexto['asunto'], aviso.contexto['texto'], aviso.clave_evento)
                    aviso.estado='enviado'; aviso.enviado_en=aviso.ultimo_intento_en; aviso.error=None
                
                except Exception as error:
                    aviso.estado='fallido'; aviso.error=f'El proveedor no aceptó el correo ({getattr(error, "codigo", type(error).__name__)}).'
                    logger.warning('Correo de pago: notificación=%s intento=%s error=%s', aviso.id, aviso.intentos, getattr(error, "codigo", type(error).__name__))

                finalizar_intento(aviso,ahora)
                db.commit() #ejecuta cambios
            except Exception as error:
                db.rollback()
                logger.warning('No se pudo procesar el correo de pago %s: %s', id, getattr(error, "codigo", type(error).__name__))
                raise
