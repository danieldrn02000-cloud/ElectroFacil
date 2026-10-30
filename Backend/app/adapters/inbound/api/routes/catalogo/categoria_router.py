from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from app.infrastructure.database.database import SessionLocal
from app.adapters.outbound.repositories.catalogo.postgres_categoria_repository import PostgresRepository
from app.application.dto.schemas.catalogo.categoria_request import CategoriaRequest
from app.application.dto.schemas.catalogo.categoria_request_update import CategoriaRequestUpdate
from app.application.use_cases.catalogo.categoria_useCases.Crear import Crear
from app.application.use_cases.catalogo.categoria_useCases.ObtenerPorId import ObtenerPorId
from app.application.use_cases.catalogo.categoria_useCases.ObtenerTodos import ObtenerTodos
from app.application.use_cases.catalogo.categoria_useCases.Actualizar import Actualizar
from app.application.use_cases.catalogo.categoria_useCases.Eliminar import Eliminar

#requerir sesion y personal sirven para definir permisos
from app.adapters.inbound.api.dependencias.sesion import requerir_personal, requerir_sesion

router = APIRouter(prefix="/categorias", tags=["categoria"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/")
def obtener_todos(nombre: str | None = None, 
                activa: bool | None = None, 
                id: int | None = None, 
                limite: int = Query(100, ge=1, le=500), 
                desplazamiento: int = Query(0, ge=0), 
                db=Depends(get_db), identidad=Depends(requerir_sesion)):
    filtros = {campo: valor for campo, valor in {
        "nombre": nombre,
        "activa": activa,
        "id": id,
    }.items() if valor is not None}
    # Una categoría desactivada deja de anunciarse al cliente, incluso si pide activa=false.
    if identidad.rol == "cliente":
        filtros["activa"] = True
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
#se pide el request, la conexion a base de datos y la identidad que solicita que autoriza solo al personal
def crear(request: CategoriaRequest, db=Depends(get_db), identidad=Depends(requerir_personal)):
    try:
        return Crear(PostgresRepository(db)).ejecutar(**request.model_dump(), rol_responsable=identidad.rol)
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "Registro duplicado o relacion/restriccion invalida") from error

@router.patch("/{id}")
def actualizar(id: int, request: CategoriaRequestUpdate, db=Depends(get_db), identidad=Depends(requerir_personal)):
    try:
        return Actualizar(PostgresRepository(db)).ejecutar(id, request.model_dump(exclude_unset=True), rol_responsable=identidad.rol)
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "Registro duplicado o relacion/restriccion invalida") from error

@router.delete("/{id}")
def eliminar(id: int, db=Depends(get_db), identidad=Depends(requerir_personal)):
    try:
        return Eliminar(PostgresRepository(db)).ejecutar(id, rol_responsable=identidad.rol)
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "Registro duplicado o relacion/restriccion invalida") from error
