import logging
from datetime import datetime, timezone
from sqlalchemy.dialects.postgresql import insert
from app.infrastructure.database.database import SessionLocal
from app.infrastructure.database import models as m
from app.domain.policies.correos_pedido import agregar_productos_al_correo, avisos_correo, siguiente_recordatorio
from app.adapters.outbound.miscelaneos.correo_resend import CorreoResend
from app.adapters.outbound.eventos.correos_reembolsos import procesar_correos_reembolsos
from app.adapters.outbound.eventos.correos_pagos import procesar_correos_pagos
from app.adapters.outbound.eventos.agenda_correos import pendientes, corresponde, finalizar_intento, siguiente_correo
from app.adapters.outbound.eventos.reloj_agenda import ejecutar_agenda, utc
from app.adapters.outbound.eventos.senal_correos import marcar_correo
from app.domain.policies.formato_fecha import formatear_fecha

logger = logging.getLogger(__name__)

#ESTE MÓDULO IMPLEMENTA EL PROCESAMIENTO DE CORREOS DE PEDIDOS: 

def normalizar_plazos(p):
    # Un ciclo representa un instante UTC, independientemente de la zona de la conexión.
    for campo in ('listo_en', 'limite_retiro', 'limite_prorroga'):
        fecha = getattr(p, campo)
        if fecha is not None: setattr(p, campo, utc(fecha))


def mismo_ciclo(aviso, pedido):
    ciclo = (aviso.contexto or {}).get('ciclo')
    try: return bool(pedido.listo_en and ciclo and utc(datetime.fromisoformat(ciclo)) == utc(pedido.listo_en))
    except (ValueError, TypeError): return False


def encolar_pedido_creado(db, pedido):
    clave = f'correo-pedido-creado:{pedido.id}'
    if db.query(m.NotificacionModel.id).filter_by(clave_evento=clave).first(): return
    usuario = db.get(m.UsuarioModel, pedido.registro_usuario)
    texto = (f'¡Recibimos tu pedido!\n\nTu pedido es el numero #{pedido.id}\n Total: ${pedido.total:.2f} MXN.\n'
             f'Recolección programada: {formatear_fecha(pedido.fecha_programada)}.\n'
             'Método de pago: pago en mostrador.\n'
             'Te avisaremos cuando tu pedido esté listo. Revisa su estado en ElectroFacil.')
    db.add(m.NotificacionModel(usuario_registro=pedido.registro_usuario, tipo='pedido_creado',
        destinatario=usuario.correo, clave_evento=clave, estado='pendiente', intentos=0,
        contexto={'pedido': pedido.id, 'asunto': f'Recibimos tu pedido con numero #{pedido.id}', 'texto': texto}))


# La clave por ciclo conserva idempotencia; cada pedido almacena su próximo recordatorio.
def encolar_correo(db, p, ahora):
    normalizar_plazos(p)
    for tipo, _, asunto, texto in avisos_correo(p, ahora):
        anteriores = db.query(m.NotificacionModel).filter(m.NotificacionModel.tipo == 'pedido_recordatorio',
            m.NotificacionModel.clave_evento.like(f'correo-pedido:{p.id}:%:{tipo}')).all()
        if any(mismo_ciclo(aviso, p) for aviso in anteriores): continue
        usuario = db.get(m.UsuarioModel, p.registro_usuario)
        clave = f'correo-pedido:{p.id}:{p.listo_en.isoformat()}:{tipo}'
        db.execute(insert(m.NotificacionModel).values(usuario_registro=p.registro_usuario,
            tipo='pedido_recordatorio', destinatario=usuario.correo, clave_evento=clave,
            contexto={'pedido': p.id, 'ciclo': p.listo_en.isoformat(), 'asunto': asunto, 'texto': texto},
            estado='pendiente', intentos=0, proximo_intento_en=ahora).on_conflict_do_nothing(index_elements=['clave_evento']))
        marcar_correo(db)
    p.proximo_recordatorio_en = siguiente_recordatorio(p, ahora)


def procesar_correos(crear_sesion=None, correo=None, ahora=None):
    crear_sesion = crear_sesion or SessionLocal
    ahora = ahora or datetime.now(timezone.utc)
    correo = correo or CorreoResend()
    with crear_sesion() as db:
        ptabla = m.OrdenPedidoModel
        ids = [fila[0] for fila in db.query(ptabla.id).filter(ptabla.proximo_recordatorio_en <= ahora)
               .order_by(ptabla.proximo_recordatorio_en, ptabla.id).limit(100).all()]
        db.rollback()
        for id in ids:
            p = db.query(ptabla).filter_by(id=id).populate_existing().with_for_update(skip_locked=True).one_or_none()
            if not p or p.proximo_recordatorio_en is None or utc(p.proximo_recordatorio_en) > ahora:
                db.rollback(); continue
            encolar_correo(db, p, ahora)
            db.commit()

        ids = [fila[0] for fila in db.query(m.NotificacionModel.id).filter(
            m.NotificacionModel.tipo.in_(['pedido_creado', 'pedido_recordatorio']), *pendientes(ahora))
            .order_by(m.NotificacionModel.id).limit(100).all()]
        db.rollback()
        for id in ids:
            n = db.get(m.NotificacionModel, id)
            pedido_id = (n.contexto or {}).get('pedido') if n else None
            # Orden pedido → aviso, compartido con preparar/cancelar/reprogramar y sus triggers.
            p = db.query(ptabla).filter_by(id=pedido_id).populate_existing().with_for_update().one_or_none()
            n = db.query(m.NotificacionModel).filter_by(id=id).populate_existing().with_for_update(skip_locked=True).one_or_none()
            if not n or not corresponde(n, ahora):
                db.rollback(); continue
            if p: normalizar_plazos(p)
            actuales = avisos_correo(p, ahora) if p else []
            if n.tipo == 'pedido_creado':
                valido = p and p.estado_pedido != 'cancelado' and not p.cancelado_en and n.clave_evento == f'correo-pedido-creado:{p.id}'
            else:
                valido = actuales and mismo_ciclo(n, p) and n.clave_evento.startswith(f'correo-pedido:{p.id}:') and n.clave_evento.endswith(f':{actuales[0][0]}')
                if valido:
                    enviados = db.query(m.NotificacionModel).filter(m.NotificacionModel.tipo == 'pedido_recordatorio',
                        m.NotificacionModel.estado == 'enviado',
                        m.NotificacionModel.clave_evento.like(f'correo-pedido:{p.id}:%:{actuales[0][0]}')).all()
                    valido = not any(mismo_ciclo(otro, p) for otro in enviados)
            if not valido:
                n.intentos = 5; n.estado = 'fallido'; n.error = 'Aviso fuera de vigencia.'
            else:
                if n.intentos == 0:
                    detalle = m.DetallePedidoModel
                    productos = db.query(detalle.nombre_producto, detalle.cantidad, detalle.precio_unitario).filter_by(
                        orden_pedido_id=p.id, activo=True).order_by(detalle.id).all()
                    # Antes de enviar, usar los límites vigentes; los reintentos conservan el texto enviado.
                    texto = actuales[0][3] if n.tipo == 'pedido_recordatorio' else n.contexto['texto']
                    texto = agregar_productos_al_correo(texto, productos)
                    n.contexto = {**n.contexto, 'texto': texto}
                n.intentos += 1; n.ultimo_intento_en = ahora
                try:
                    correo.enviar_pedido(n.destinatario, n.contexto['asunto'], n.contexto['texto'], n.clave_evento)
                    n.estado = 'enviado'; n.enviado_en = ahora; n.error = None
                except Exception as error:
                    n.estado = 'fallido'; n.error = 'El proveedor no pudo aceptar el correo.'
                    logger.warning('Correo de pedido: notificación=%s intento=%s error=%s', n.id, n.intentos, getattr(error, "codigo", type(error).__name__))
            finalizar_intento(n, ahora)
            db.commit()


def procesar_agenda_correos():
    # Un fallo de un módulo no impide atender el resto. Ante fallo SQL se recupera en 30 s.
    errores = []
    for proceso in (procesar_correos, procesar_correos_reembolsos, procesar_correos_pagos):
        try: proceso()
        except Exception:
            logger.exception('No se pudo ejecutar %s.', proceso.__name__)
            errores.append(proceso.__name__)
    if errores: raise RuntimeError('No se pudo completar la agenda de correos.')
    
    with SessionLocal() as db:
        fila = db.query(m.OrdenPedidoModel.proximo_recordatorio_en).filter(
            m.OrdenPedidoModel.proximo_recordatorio_en.is_not(None)).order_by(m.OrdenPedidoModel.proximo_recordatorio_en).first()
        fechas = [utc(fila[0])] if fila else []
        correo = siguiente_correo(db)
        if correo: fechas.append(correo)
        return min(fechas, default=None)


async def ciclo_correos(cambios, lista):
    await ejecutar_agenda(procesar_agenda_correos, cambios, lista)
