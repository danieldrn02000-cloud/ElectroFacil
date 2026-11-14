from uuid import UUID

from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel, ConfigDict, Field

from app.adapters.inbound.api.dependencias.sesion import requerir_sesion, get_db_sesion

from app.adapters.inbound.api.routes.catalogo.carrito_actual_router import ejecutar
from app.application.use_cases.pago.GestionarReembolsoCliente import GestionarReembolsoCliente
from app.adapters.outbound.repositories.pago.postgres_reembolso_cliente_repository import PostgresReembolsoClienteRepository

router = APIRouter(prefix='/mis-reembolsos', tags=['solicitudes del cliente'])

# Identidad, importe, cantidad y estado siempre se obtienen del servidor.
class SolicitudRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    pedido_id: int = Field(gt=0, strict=True)
    detalle_id: int = Field(gt=0, strict=True)
    motivo: str = Field(min_length=10, max_length=2000)
    clave_idempotencia: UUID

#inicializa caso de uso
def caso(db=Depends(get_db_sesion)):
    return GestionarReembolsoCliente(PostgresReembolsoClienteRepository(db))

#/mis-reembolsos/
@router.post('', status_code=201)
def solicitar(datos: SolicitudRequest, response: Response, actor=Depends(requerir_sesion), uc=Depends(caso)):
    response.headers['Cache-Control'] = 'no-store'
    return ejecutar(lambda: uc.solicitar(actor, datos.pedido_id, datos.detalle_id, datos.motivo, datos.clave_idempotencia))

#/mis-reembolsos/123/cancelar
@router.post('/{solicitud_id}/cancelar')
def cancelar(solicitud_id: int, response: Response, actor=Depends(requerir_sesion), uc=Depends(caso)):
    response.headers['Cache-Control'] = 'no-store'
    return ejecutar(lambda: uc.cancelar(actor, solicitud_id))
