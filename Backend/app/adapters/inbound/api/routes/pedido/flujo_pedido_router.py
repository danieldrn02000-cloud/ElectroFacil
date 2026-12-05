import asyncio
import os
from types import SimpleNamespace #sirve para crea un objeto sencillo con atributos, sin definir clase propia
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect, HTTPException, Response
from pydantic import BaseModel, ConfigDict, Field

from app.adapters.inbound.api.dependencias.sesion import requerir_sesion, requerir_personal, get_db_sesion
from app.adapters.inbound.api.routes.catalogo.carrito_actual_router import ejecutar
from app.adapters.outbound.repositories.pedido.postgres_flujo_pedido_repository import PostgresFlujoPedidoRepository
from app.adapters.outbound.repositories.pedido.postgres_avisos_pedido_repository import PostgresAvisosPedidoRepository

from app.application.use_cases.pedido.GestionarAvisosPedidos import GestionarAvisosPedidos
from app.application.use_cases.pedido.GestionarPedidoFisico import GestionarPedidoFisico
from app.application.dto.schemas.pedido.pedido_fisico_request import PedidoFisicoRequest, EntregarPedidoRequest
from app.infrastructure.database.database import SessionLocal
from app.infrastructure.database.models.usuario.usuario import UsuarioModel

from app.application.use_cases.usuario.sesiones_usuario_UC.ValidarToken import ValidarToken
from app.adapters.outbound.repositories.usuario.postgres_sesiones_usuarios_repository import PostgresRepository as Sesiones

from app.application.use_cases.pedido.GestionarAvisosCliente import GestionarAvisosCliente
from app.adapters.outbound.repositories.pedido.postgres_avisos_cliente_repository import PostgresAvisosClienteRepository

from app.adapters.outbound.seguridad.credenciales_recoleccion import CredencialesRecoleccionSeguras
from app.adapters.outbound.archivos.qr_recoleccion import imagen_qr
from app.domain.policies.recoleccion_pedido import IntentosRecoleccionExcedidos

router=APIRouter(prefix='/pedidos-flujo',tags=['pedidos físicos'])
#construye las despendencias
def caso(db=Depends(get_db_sesion)):
    try: credenciales = CredencialesRecoleccionSeguras(os.getenv('REGISTRATION_CODE_SECRET', ''))
    except RuntimeError as error:
        raise HTTPException(503, 'Configura el secreto de recolección en el backend.') from error
    return GestionarPedidoFisico(PostgresFlujoPedidoRepository(db, credenciales))

# Solo el propietario recibe el QR y el código; las lecturas generales no los incluyen.
@router.get('/{pedido_id}/recoleccion')
def recoleccion(pedido_id: int, response: Response, actor=Depends(requerir_sesion), uc=Depends(caso)):
    response.headers['Cache-Control'] = 'no-store, private'
    response.headers['Pragma'] = 'no-cache'
    
    try: datos = ejecutar(lambda: uc.recoleccion(actor, pedido_id))
    except RuntimeError as error:
        raise HTTPException(503, 'No se pudieron recuperar los códigos de recolección. Revisa la configuración del servidor.') from error
    return {'codigo': datos['codigo'], 'qr': imagen_qr(datos['contenido_qr']), 'valido': datos['valido']}

#Crear pedido fisico desde carrito de compras. Se requiere sesión de cliente.
@router.post('/cliente')
def crear(request: PedidoFisicoRequest,actor=Depends(requerir_sesion),uc=Depends(caso)):
    return ejecutar(lambda:uc.crear(actor,request.carrito_id,request.revision,request.fecha_programada))

#Para marcar un detalle de pedido como listo, se requiere sesión de personal.
@router.post('/{pedido_id}/detalles/{detalle_id}/listo')
def detalle_listo(pedido_id:int,detalle_id:int,actor=Depends(requerir_personal),uc=Depends(caso)):
    return ejecutar(lambda:uc.preparar(actor,pedido_id,detalle_id))

#Marcar un pedido como listo
@router.post('/{pedido_id}/listo')
def listo(pedido_id:int,actor=Depends(requerir_personal),uc=Depends(caso)):
    return ejecutar(lambda:uc.preparar(actor,pedido_id))

#entregar pedido
@router.post('/{pedido_id}/entregar')
def entregar(pedido_id:int,request:EntregarPedidoRequest,actor=Depends(requerir_personal),uc=Depends(caso)):
    try:
        return ejecutar(lambda:uc.entregar(actor,pedido_id,request.metodo,request.identificacion,request.credencial.get_secret_value()))
    except IntentosRecoleccionExcedidos as error:
        raise HTTPException(429, str(error), headers={'Retry-After': '300'}) from error

class LecturaRequest(BaseModel):
    model_config=ConfigDict(extra='forbid')
    hasta_evento:int=Field(ge=0,strict=True)

#Obtener estado de avisos de pedidos
@router.get('/avisos/estado')
def estado(actor=Depends(requerir_personal),db=Depends(get_db_sesion)):
    return GestionarAvisosPedidos(PostgresAvisosPedidoRepository(db)).estado(actor)

#Marcar avisos de pedidos como vistos
@router.post('/avisos/vistos')
def vistos(request:LecturaRequest,actor=Depends(requerir_personal),db=Depends(get_db_sesion)):
    return GestionarAvisosPedidos(PostgresAvisosPedidoRepository(db)).reconocer(actor,request.hasta_evento)

# Autenticación de solo lectura para sockets: comprueba revocación y expiración sin inventar actividad.
def autenticar_socket(token, cliente=False):
    #comprueba que el token corresponda a una sesión vigente
    #que la cuenta esté activa
    with SessionLocal() as db:
        sesion=ValidarToken(Sesiones(db)).ejecutar(token) if token else None
        usuario=db.get(UsuarioModel,sesion.usuario_registro) if sesion else None
        
        if not usuario or usuario.estado!='activo' or usuario.rol not in ({'cliente'} if cliente else {'administrador','trabajador'}):
            raise PermissionError('Sesión no válida.')

        #se crea un objeto sencillo
        return SimpleNamespace(registro=usuario.registro, rol=usuario.rol,
                               sesion_id=sesion.id, expira_en=sesion.expira_en)


def estado_socket(identidad, cliente=False, reembolsos=False):
    # La identidad se autenticó en la conexión; consultar solo el resumen del canal.
    with SessionLocal() as db:
        if reembolsos:
            from app.adapters.outbound.repositories.pago.postgres_avisos_reembolso_repository import PostgresAvisosReembolsoRepository
            estado = GestionarAvisosPedidos(PostgresAvisosReembolsoRepository(db)).estado(identidad)
        else:
            estado = (GestionarAvisosCliente(PostgresAvisosClienteRepository(db)) if cliente else GestionarAvisosPedidos(PostgresAvisosPedidoRepository(db))).estado(identidad)
        return {**estado, "registro": identidad.registro}

@router.get('/mis-avisos/estado')
def estado_cliente(actor=Depends(requerir_sesion),db=Depends(get_db_sesion)):
    return ejecutar(lambda: GestionarAvisosCliente(PostgresAvisosClienteRepository(db)).estado(actor))

@router.post('/mis-avisos/vistos')
def vistos_cliente(request:LecturaRequest,actor=Depends(requerir_sesion),db=Depends(get_db_sesion)):
    return ejecutar(lambda: GestionarAvisosCliente(PostgresAvisosClienteRepository(db)).reconocer(actor,request.hasta_evento))

@router.websocket('/avisos/ws')
async def avisos(websocket:WebSocket):
    await transmitir(websocket)

@router.websocket('/mis-avisos/ws')
async def avisos_cliente(websocket:WebSocket):
    await transmitir(websocket, cliente=True)

#transimitir concentra la comunicacion websocket. Los dos endpoints anteriores la llaman, distinguiendo con cliente=true
async def transmitir(websocket:WebSocket, cliente=False, reembolsos=False):
    # Configuración de Origin para sockets; el middleware CORS no cubre WebSockets.
    from app.adapters.inbound.api.seguridad_origen import normalizar_origen, origenes_permitidos
    try:
        origen = normalizar_origen(websocket.headers.get('origin'))
        permitidos = origenes_permitidos(os.getenv('CORS_ORIGINS', ''))
    except (ValueError, RuntimeError):
        await websocket.close(code=1008); return

    # Si no hay origen o no está permitido, cerrar la conexión con código 1008 (policy violation).
    if origen not in permitidos:
        await websocket.close(code=1008); return

    token=websocket.cookies.get('sesion')
    # Suscribir antes de autenticar también recupera una revocación durante el handshake.
    escucha = websocket.app.state.avisos_pedidos
    cola = escucha.suscribir()
    try:
        identidad = await asyncio.to_thread(autenticar_socket,token,cliente)
        await websocket.accept()
        #envia un resumen inicial
        # Registrar la cola antes de la instantánea evita pérdidas durante la conexión.
        await websocket.send_json({
            'tipo': 'resumen', **await asyncio.to_thread(estado_socket, identidad, cliente, reembolsos),
            'refrescar': True, 'sincronizar_stock': not reembolsos and escucha.conexion is not None,
        })
        while True:
            # El vencimiento ya conocido no necesita consultar sesiones en PostgreSQL.
            vencimiento = identidad.expira_en
            if vencimiento.tzinfo is None: vencimiento = vencimiento.replace(tzinfo=timezone.utc)
            restante = (vencimiento - datetime.now(timezone.utc)).total_seconds()
            if restante <= 0: raise PermissionError('Sesión vencida.')
            try: dato = await asyncio.wait_for(cola.get(), timeout=min(15, restante))
            except asyncio.TimeoutError: dato = {'tipo':'latido'}

            if dato['tipo'] == 'latido':
                await websocket.send_json({'tipo':'latido'})
                continue
            if dato.get('recurso') == 'sesiones':
                if dato.get('sesion_id') == identidad.sesion_id or dato.get('registro') == identidad.registro:
                    raise PermissionError('Sesión revocada.')
                continue
            if dato['tipo'] == 'sincronizar':
                # Tras perder LISTEN pueden haberse perdido revocaciones: reconectar y autenticar.
                await websocket.close(code=1012)
                return
            if dato.get('recurso') == 'stock':
                if not reembolsos:
                    await websocket.send_json({'tipo': 'stock'})
                continue
            # Los módulos comparten LISTEN, pero cada socket conserva su estado y cursor propios.
            if dato.get('recurso') not in (None, 'pedidos', 'reembolsos'): continue
            if (dato.get('recurso') == 'reembolsos') != reembolsos: continue

            #filtro para clientes, en donde un cliente solo procesa las señales dirigidas a su cuenta
            if cliente and dato.get('registro') != identidad.registro: continue

            estado = await asyncio.to_thread(estado_socket,identidad,cliente,reembolsos)
            await websocket.send_json({'tipo': dato['tipo'], **estado, 'refrescar':True})
    except PermissionError:
        # Cambiar el rol revoca la sesión; el navegador puede haber cerrado ya su extremo.
        try: await websocket.close(code=1008)
        except (WebSocketDisconnect, RuntimeError): pass
    except WebSocketDisconnect: pass

    except Exception:
        try: await websocket.close(code=1013)
        
        except (WebSocketDisconnect, RuntimeError): pass
    finally: escucha.retirar(cola)
