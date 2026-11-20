from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query

from app.adapters.inbound.api.dependencias.sesion import get_db_sesion
from app.adapters.inbound.api.dependencias.sugerencias import requerir_cliente_sugerencias, requerir_administrador_sugerencias
from app.adapters.outbound.repositories.miscelaneos.postgres_sugerencias_repository import PostgresRepository
from app.application.dto.schemas.miscelaneos.sugerencia_request import SugerenciaRequest, SugerenciaResponse
from app.application.use_cases.miscelaneos.sugerencias_UC.Crear import Crear
from app.application.use_cases.miscelaneos.sugerencias_UC.ObtenerTodos import ObtenerTodos
from app.domain.policies.lenguaje_sugerencia import LenguajeSugerenciaInapropiado


# Solo dos operaciones; no hay rutas PUT, PATCH ni DELETE.
router = APIRouter(prefix="/sugerencias", tags=["sugerencias"])


@router.post("/", status_code=201, response_model=SugerenciaResponse)
def crear(request: SugerenciaRequest, db=Depends(get_db_sesion), identidad=Depends(requerir_cliente_sugerencias)):
    try:
        return Crear(PostgresRepository(db)).ejecutar(request.opinion, rol_responsable=identidad.rol)
    except LenguajeSugerenciaInapropiado as error:
        raise HTTPException(422, {'codigo':'SUGERENCIA_LENGUAJE_INAPROPIADO', 'mensaje':str(error), 'tono':'peligro'}) from error
    except ValueError as error:
        raise HTTPException(400, str(error)) from error


@router.get("/", response_model=list[SugerenciaResponse])
def obtener_todos(fecha: date | None = None,
                  zona_horaria: str = Query("America/Mexico_City", max_length=100),
                  limite: int = Query(20, ge=1, le=100),
                  desplazamiento: int = Query(0, ge=0),
                  db=Depends(get_db_sesion), identidad=Depends(requerir_administrador_sugerencias)):
    try:
        return ObtenerTodos(PostgresRepository(db)).ejecutar(
            limite, desplazamiento, fecha, zona_horaria, rol_responsable=identidad.rol)
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
