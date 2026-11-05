from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from app.adapters.inbound.api.dependencias.sesion import requerir_personal, get_db_sesion
from app.adapters.outbound.repositories.catalogo.postgres_abastecimiento_repository import PostgresAbastecimientoRepository
from app.application.use_cases.catalogo.RegistrarMovimientoStock import RegistrarMovimientoStock

# No se reciben stock final, propietario o porcentaje desde el navegador.
class MovimientoStockRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    producto_id: int = Field(gt=0, strict=True)
    delta: int = Field(ge=-2147483647, le=2147483647, strict=True)
    stock_referencia: int | None = Field(default=None, ge=0, le=2147483647, strict=True)
    clave_operacion: UUID

router = APIRouter(prefix='/inventario', tags=['abastecimiento'])

@router.post('/abastecimientos')
def registrar(request: MovimientoStockRequest, actor=Depends(requerir_personal), db=Depends(get_db_sesion)):
    try:
        return RegistrarMovimientoStock(PostgresAbastecimientoRepository(db)).ejecutar(
            actor, request.producto_id, request.delta, request.stock_referencia, str(request.clave_operacion))
    except PermissionError as error:
        raise HTTPException(403, str(error)) from error
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(409, str(error)) from error
