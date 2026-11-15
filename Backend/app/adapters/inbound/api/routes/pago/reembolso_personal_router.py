from fastapi import APIRouter, Depends, Response, WebSocket
from pydantic import BaseModel, ConfigDict, Field
from typing import Literal
from app.adapters.inbound.api.dependencias.sesion import requerir_personal, get_db_sesion
from app.adapters.inbound.api.routes.catalogo.carrito_actual_router import ejecutar
from app.adapters.inbound.api.routes.pedido.flujo_pedido_router import transmitir, LecturaRequest
from app.adapters.outbound.repositories.pago.postgres_reembolso_personal_repository import PostgresReembolsoPersonalRepository
from app.adapters.outbound.repositories.pago.postgres_avisos_reembolso_repository import PostgresAvisosReembolsoRepository
from app.application.use_cases.pago.GestionarReembolsoPersonal import GestionarReembolsoPersonal
from app.application.use_cases.pedido.GestionarAvisosPedidos import GestionarAvisosPedidos

router = APIRouter(prefix='/reembolsos-personal', tags=['reembolsos del personal'])


# Los importes, el revisor y las fechas siempre proceden del servidor.
class DecisionRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    decision: Literal['aprobado', 'denegado']
    motivo: str = Field(default='', max_length=2000)


class FinalizarRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    codigo: str = Field(strict=True, pattern=r'^[0-9]{6}$')


class CategoriaRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    categoria_id: int = Field(gt=0, strict=True)


def caso(db=Depends(get_db_sesion)):
    return GestionarReembolsoPersonal(PostgresReembolsoPersonalRepository(db))


@router.post('/{solicitud_id}/decision')
def decidir(solicitud_id: int, datos: DecisionRequest, response: Response, actor=Depends(requerir_personal), uc=Depends(caso)):
    response.headers['Cache-Control'] = 'no-store'
    return ejecutar(lambda: uc.decidir(actor, solicitud_id, datos.decision, datos.motivo))


@router.post('/{solicitud_id}/finalizar')
def finalizar(solicitud_id: int, datos: FinalizarRequest, response: Response, actor=Depends(requerir_personal), uc=Depends(caso)):
    response.headers['Cache-Control'] = 'no-store'
    return ejecutar(lambda: uc.finalizar(actor, solicitud_id, datos.codigo))


@router.post('/categorias-sin-garantia', status_code=201)
def agregar(datos: CategoriaRequest, actor=Depends(requerir_personal), uc=Depends(caso)):
    return ejecutar(lambda: uc.agregar_categoria(actor, datos.categoria_id))


@router.delete('/categorias-sin-garantia/{exclusion_id}')
def eliminar(exclusion_id: int, actor=Depends(requerir_personal), uc=Depends(caso)):
    return ejecutar(lambda: uc.eliminar_categoria(actor, exclusion_id))


@router.get('/avisos/estado')
def estado(actor=Depends(requerir_personal), db=Depends(get_db_sesion)):
    return GestionarAvisosPedidos(PostgresAvisosReembolsoRepository(db)).estado(actor)


@router.post('/avisos/vistos')
def vistos(datos: LecturaRequest, actor=Depends(requerir_personal), db=Depends(get_db_sesion)):
    return GestionarAvisosPedidos(PostgresAvisosReembolsoRepository(db)).reconocer(actor, datos.hasta_evento)


@router.websocket('/avisos/ws')
async def avisos(websocket: WebSocket):
    await transmitir(websocket, reembolsos=True)
