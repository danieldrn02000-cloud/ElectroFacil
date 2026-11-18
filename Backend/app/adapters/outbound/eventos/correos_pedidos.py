import asyncio
import logging
from datetime import datetime, timezone
from sqlalchemy.dialects.postgresql import insert
from app.infrastructure.database.database import SessionLocal
from app.infrastructure.database import models as m
from app.domain.policies.correos_pedido import avisos_correo
from app.adapters.outbound.miscelaneos.correo_resend import CorreoResend
from app.adapters.outbound.eventos.correos_reembolsos import procesar_correos_reembolsos
from app.adapters.outbound.eventos.correos_pagos import procesar_correos_pagos

# Outbox existente: clave por pedido, preparación y recordatorio. El envío no bloquea la petición HTTP.
def encolar_correo(db, p, ahora):
    for tipo, _, asunto, texto in avisos_correo(p, ahora):
        usuario = db.get(m.UsuarioModel, p.registro_usuario)
        
        clave = f'correo-pedido:{p.id}:{p.listo_en.isoformat()}:{tipo}'
        #se añade registro en tabla de usuarios
        db.execute(insert(m.NotificacionModel).values(usuario_registro=p.registro_usuario,
            tipo='pedido_recordatorio', destinatario=usuario.correo, clave_evento=clave,
            contexto={'pedido': p.id, 'ciclo': p.listo_en.isoformat(), 'asunto': asunto, 'texto': texto},
            estado='pendiente', intentos=0).on_conflict_do_nothing(index_elements=['clave_evento']))

def procesar_correos():
    #se obtiene fecha actual
    ahora = datetime.now(timezone.utc)

    with SessionLocal() as db:
        #se obtiene id del pedido
        ids = [p[0] for p in db.query(m.OrdenPedidoModel.id).filter(
            m.OrdenPedidoModel.estado_pedido.in_(['listo', 'prorroga']), m.OrdenPedidoModel.listo_en.is_not(None)).all()]

        #se encola correo y se a¿ejecutan los cambios en la vase de datos
        for id in ids:
            p = db.query(m.OrdenPedidoModel).filter_by(id=id).with_for_update().one()
            encolar_correo(db, p, ahora)
            db.commit()

        #reintento de pedidos
        ids = [n[0] for n in db.query(m.NotificacionModel.id).filter(
            m.NotificacionModel.tipo == 'pedido_recordatorio', m.NotificacionModel.estado.in_(['pendiente','fallido']),
            m.NotificacionModel.intentos < 5).order_by(m.NotificacionModel.id).all()]
        db.rollback()
        
        for id in ids:
            # Orden pedido → aviso, compartido con preparar/cancelar/reprogramar.
            n = db.get(m.NotificacionModel, id)
            p = db.query(m.OrdenPedidoModel).filter_by(id=n.contexto['pedido']).with_for_update().one()
            n = db.query(m.NotificacionModel).filter_by(id=id).populate_existing().with_for_update().one()
        
            if n.estado == 'enviado' or n.intentos >= 5:
                db.rollback(); continue
        
            actuales = avisos_correo(p, ahora)
            valido = actuales and n.clave_evento == f'correo-pedido:{p.id}:{p.listo_en.isoformat()}:{actuales[0][0]}'
        
            if not valido:
                n.intentos = 5; n.estado = 'fallido'; n.error = 'Aviso fuera de vigencia.'
            else:
                n.intentos += 1; n.ultimo_intento_en = ahora
                try:
                    CorreoResend().enviar_pedido(n.destinatario, n.contexto['asunto'], n.contexto['texto'], n.clave_evento)
                    n.estado = 'enviado'; n.enviado_en = ahora; n.error = None
                except Exception:
                    n.estado = 'fallido'; n.error = 'El proveedor no pudo aceptar el correo.'
            db.commit()


async def ciclo_correos():
    while True:
        # Un fallo de recordatorios no impide enviar las decisiones de reembolso.
        for proceso in (procesar_correos, procesar_correos_reembolsos, procesar_correos_pagos):
            try: await asyncio.to_thread(proceso)
            except Exception: logging.getLogger(__name__).warning('No se pudo ejecutar %s; se reintentará.', proceso.__name__)
        await asyncio.sleep(60)
