import os
from base64 import urlsafe_b64encode
from datetime import datetime
from hashlib import sha256

from cryptography.fernet import Fernet
from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, ConfigDict, Field

from app.adapters.inbound.api.dependencias.sesion import get_db_sesion, requerir_sesion
from app.adapters.inbound.api.routes.catalogo.carrito_actual_router import ejecutar
from app.adapters.outbound.repositories.pedido.postgres_cambios_pedido_repository import PostgresCambiosPedidoRepository
from app.adapters.outbound.repositories.pedido.postgres_devolucion_pedido_repository import PostgresDevolucionPedidoRepository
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


def devoluciones(db=Depends(get_db_sesion)):
    secreto = os.getenv('REGISTRATION_CODE_SECRET', '')
    if len(secreto) < 32:
        raise HTTPException(503, 'El servicio de códigos de devolución no está disponible.')
    clave = sha256(('electrofacil:devolucion:v1:' + secreto).encode()).digest()
    return PostgresDevolucionPedidoRepository(db, Fernet(urlsafe_b64encode(clave)))


class ValidarDevolucionRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    codigo: str = Field(pattern=r'^[0-9]{6}$')


@router.get('/{pedido_id}/devolucion')
def obtener_devolucion(pedido_id: int, response: Response, actor=Depends(requerir_sesion), repo=Depends(devoluciones)):
    response.headers['Cache-Control'] = 'no-store, private'
    return ejecutar(lambda: repo.solicitar(actor, pedido_id, crear=False))


@router.post('/{pedido_id}/devolucion')
def solicitar_devolucion(pedido_id: int, response: Response, actor=Depends(requerir_sesion), repo=Depends(devoluciones)):
    response.headers['Cache-Control'] = 'no-store, private'
    return ejecutar(lambda: repo.solicitar(actor, pedido_id, crear=True))


@router.post('/{pedido_id}/devolucion/finalizar')
def finalizar_devolucion(pedido_id: int, request: ValidarDevolucionRequest, actor=Depends(requerir_sesion), repo=Depends(devoluciones)):
    return ejecutar(lambda: repo.finalizar(actor, pedido_id, request.codigo))
