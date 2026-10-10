from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from app.infrastructure.database.database import SessionLocal
from app.adapters.outbound.repositories.pedido.postgres_franja_recoleccion_repository import PostgresRepository
from app.application.dto.schemas.pedido.franja_recoleccion_request import FranjaRecoleccionRequest
from app.application.dto.schemas.pedido.franja_recoleccion_request_update import FranjaRecoleccionRequestUpdate
from app.application.use_cases.pedido.franja_recoleccion_UC.Crear import Crear
from app.application.use_cases.pedido.franja_recoleccion_UC.ObtenerPorId import ObtenerPorId
from app.application.use_cases.pedido.franja_recoleccion_UC.ObtenerTodos import ObtenerTodos
from app.application.use_cases.pedido.franja_recoleccion_UC.Actualizar import Actualizar
from app.application.use_cases.pedido.franja_recoleccion_UC.Eliminar import Eliminar

router = APIRouter(prefix="/franja_recoleccion", tags=["franja_recoleccion"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/")
def obtener_todos(cupo: int | None = None, activo: bool | None = None, id: int | None = None, inicio: datetime | None = None, limite: int = Query(100, ge=1, le=500), desplazamiento: int = Query(0, ge=0), db=Depends(get_db)):
    filtros = {campo: valor for campo, valor in {
        "cupo": cupo,
        "activo": activo,
        "id": id,
        "inicio": inicio,
    }.items() if valor is not None}
    try:
        return ObtenerTodos(PostgresRepository(db)).ejecutar(limite, desplazamiento, filtros)
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "Registro duplicado o relacion/restriccion invalida") from error

@router.get("/{id}")
def obtener_por_id(id: int, db=Depends(get_db)):
    try:
        return ObtenerPorId(PostgresRepository(db)).ejecutar(id)
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "Registro duplicado o relacion/restriccion invalida") from error

@router.post("/", status_code=201)
def crear(request: FranjaRecoleccionRequest, db=Depends(get_db)):
    try:
        return Crear(PostgresRepository(db)).ejecutar(**request.model_dump())
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "Registro duplicado o relacion/restriccion invalida") from error

@router.patch("/{id}")
def actualizar(id: int, request: FranjaRecoleccionRequestUpdate, db=Depends(get_db)):
    try:
        return Actualizar(PostgresRepository(db)).ejecutar(id, request.model_dump(exclude_unset=True))
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "Registro duplicado o relacion/restriccion invalida") from error

@router.delete("/{id}")
def eliminar(id: int, db=Depends(get_db)):
    try:
        return Eliminar(PostgresRepository(db)).ejecutar(id)
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "Registro duplicado o relacion/restriccion invalida") from error
