from fastapi import APIRouter, Depends, HTTPException, Query
from app.adapters.inbound.api.dependencias.sesion import get_db_sesion, requerir_sesion
from app.adapters.outbound.consultas.postgres_lecturas_repository import PostgresLecturasRepository
from app.application.dto.outputs.sesion.resultado_mi_sesion import ResultadoMiSesion
from app.application.use_cases.consultas.ListarDatos import ListarDatos


# Adaptador GET: la identidad viene de la cookie, nunca de un registro enviado en la URL.
router = APIRouter(prefix="/lecturas", tags=["lecturas autenticadas"])

@router.get("/{recurso}")
def listar(
    recurso: str,
    limite: int = Query(100, ge=1, le=500),
    desplazamiento: int = Query(0, ge=0),
    identidad: ResultadoMiSesion = Depends(requerir_sesion), #verifica sesion
    db=Depends(get_db_sesion),
):
    try:
        return ListarDatos(PostgresLecturasRepository(db)).ejecutar(
            recurso, identidad.registro, identidad.rol, limite, desplazamiento,
        )
    except PermissionError as error:
        raise HTTPException(403, str(error)) from error
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
