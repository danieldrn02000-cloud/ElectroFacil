import asyncio
import json
import os
from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from app.adapters.inbound.api.dependencias.sesion import requerir_sesion, requerir_personal, get_db_sesion
from app.adapters.inbound.api.routes.catalogo.carrito_actual_router import ejecutar
from app.adapters.outbound.repositories.pedido.postgres_flujo_pedido_repository import PostgresFlujoPedidoRepository
from app.adapters.outbound.repositories.pedido.postgres_avisos_pedido_repository import PostgresAvisosPedidoRepository
from app.application.use_cases.pedido.GestionarAvisosPedidos import GestionarAvisosPedidos
from app.application.use_cases.pedido.GestionarPedidoFisico import GestionarPedidoFisico
from app.application.dto.schemas.pedido.pedido_fisico_request import PedidoFisicoRequest, EntregarPedidoRequest
from app.adapters.outbound.eventos.redis_pedidos import publicar_pendientes, cliente_async, CANAL
from app.infrastructure.database.database import SessionLocal
from app.infrastructure.database.models.usuario.usuario import UsuarioModel
from app.application.use_cases.usuario.sesiones_usuario_UC.ValidarToken import ValidarToken
from app.adapters.outbound.repositories.usuario.postgres_sesiones_usuarios_repository import PostgresRepository as Sesiones

router=APIRouter(prefix='/pedidos-flujo',tags=['pedidos físicos'])
def caso(db=Depends(get_db_sesion)): return GestionarPedidoFisico(PostgresFlujoPedidoRepository(db))

@router.post('/cliente')
def crear(request: PedidoFisicoRequest,actor=Depends(requerir_sesion),uc=Depends(caso)):
    resultado=ejecutar(lambda:uc.crear(actor,request.carrito_id,request.revision,request.fecha_programada))
    try: publicar_pendientes()
    except Exception: pass # El evento ya está en la transacción; el publicador lo reintentará.
    return resultado

@router.post('/{pedido_id}/detalles/{detalle_id}/listo')
def detalle_listo(pedido_id:int,detalle_id:int,actor=Depends(requerir_personal),uc=Depends(caso)):
    return ejecutar(lambda:uc.preparar(actor,pedido_id,detalle_id))

@router.post('/{pedido_id}/listo')
def listo(pedido_id:int,actor=Depends(requerir_personal),uc=Depends(caso)):
    return ejecutar(lambda:uc.preparar(actor,pedido_id))

@router.post('/{pedido_id}/entregar')
def entregar(pedido_id:int,request:EntregarPedidoRequest,actor=Depends(requerir_personal),uc=Depends(caso)):
    return ejecutar(lambda:uc.entregar(actor,pedido_id,request.metodo))

class LecturaRequest(BaseModel):
    model_config=ConfigDict(extra='forbid')
    hasta_evento:int=Field(ge=0,strict=True)

@router.get('/avisos/estado')
def estado(actor=Depends(requerir_personal),db=Depends(get_db_sesion)):
    return GestionarAvisosPedidos(PostgresAvisosPedidoRepository(db)).estado(actor)

@router.post('/avisos/vistos')
def vistos(request:LecturaRequest,actor=Depends(requerir_personal),db=Depends(get_db_sesion)):
    return GestionarAvisosPedidos(PostgresAvisosPedidoRepository(db)).reconocer(actor,request.hasta_evento)

# Autenticación de solo lectura para sockets: comprueba revocación y expiración sin inventar actividad.
def estado_socket(token):
    with SessionLocal() as db:
        sesion=ValidarToken(Sesiones(db)).ejecutar(token) if token else None
        usuario=db.get(UsuarioModel,sesion.usuario_registro) if sesion else None
        if not usuario or usuario.estado!='activo' or usuario.rol not in {'administrador','trabajador'}:
            raise PermissionError('Sesión no válida.')
        return GestionarAvisosPedidos(PostgresAvisosPedidoRepository(db)).estado(usuario)

@router.websocket('/avisos/ws')
async def avisos(websocket:WebSocket):
    origen=websocket.headers.get('origin')
    permitidos={o.strip().rstrip('/') for o in os.getenv('CORS_ORIGINS','').split(',') if o.strip()}
    if not origen or origen.rstrip('/') not in permitidos:
        await websocket.close(code=1008); return
    token=websocket.cookies.get('sesion')
    try: await asyncio.to_thread(estado_socket,token)
    except PermissionError:
        await websocket.close(code=1008); return
    await websocket.accept()
    cliente=cliente_async()
    try:
        async with cliente.pubsub() as suscripcion:
            # Suscribir antes de la instantánea evita perder pedidos durante la conexión inicial.
            await suscripcion.subscribe(CANAL)
            await websocket.send_json({'tipo':'resumen',**await asyncio.to_thread(estado_socket,token)})
            while True:
                mensaje=await suscripcion.get_message(ignore_subscribe_messages=True,timeout=15)
                estado=await asyncio.to_thread(estado_socket,token)
                if mensaje:
                    dato=json.loads(mensaje['data'])
                    await websocket.send_json({'tipo':'nuevo','evento':dato['evento'],**estado})
                else: await websocket.send_json({'tipo':'latido'})
    except PermissionError: await websocket.close(code=1008)
    except WebSocketDisconnect: pass
    except Exception:
        # Redis puede reiniciarse: el cliente reconecta y recupera pendientes desde PostgreSQL.
        try: await websocket.close(code=1013)
        except RuntimeError: pass
    finally: await cliente.aclose()
