from datetime import datetime
from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel, ConfigDict

from app.adapters.inbound.api.dependencias.sesion import get_db_sesion, requerir_sesion
from app.adapters.inbound.api.routes.catalogo.carrito_actual_router import ejecutar
from app.adapters.outbound.repositories.pedido.postgres_cambios_pedido_repository import PostgresCambiosPedidoRepository
from app.application.use_cases.pedido.GestionarCambiosPedido import GestionarCambiosPedido


# La identidad nunca se recibe en el formulario del cliente.
router = APIRouter(prefix='/pedidos-flujo', tags=['cambios de pedido'])

class ReprogramarRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    fecha_programada: datetime

def caso(db=Depends(get_db_sesion)):
    return GestionarCambiosPedido(PostgresCambiosPedidoRepository(db))

@router.post('/{pedido_id}/cancelar')
def cancelar(pedido_id: int, response: Response, actor=Depends(requerir_sesion), uc=Depends(caso)):
    response.headers['Cache-Control'] = 'no-store'
    return ejecutar(lambda: uc.cancelar(actor, pedido_id))

@router.post('/{pedido_id}/reprogramar')
def reprogramar(pedido_id: int, request: ReprogramarRequest, response: Response, actor=Depends(requerir_sesion), uc=Depends(caso)):
    response.headers['Cache-Control'] = 'no-store'
    return ejecutar(lambda: uc.reprogramar(actor, pedido_id, request.fecha_programada))
