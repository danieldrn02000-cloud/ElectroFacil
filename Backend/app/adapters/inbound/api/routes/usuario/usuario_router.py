from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from app.infrastructure.database.database import SessionLocal
from app.adapters.outbound.repositories.usuario.postgres_usuario_repository import PostgresRepository
from app.application.dto.schemas.usuario.usuario_request import UsuarioRequest
from app.application.dto.schemas.usuario.usuario_request_update import UsuarioRequestUpdate
from app.application.use_cases.usuario.usuario_useCases.Crear import Crear
from app.application.use_cases.usuario.usuario_useCases.ObtenerPorRegistro import ObtenerPorRegistro
from app.application.use_cases.usuario.usuario_useCases.ObtenerTodos import ObtenerTodos
from app.application.use_cases.usuario.usuario_useCases.Actualizar import Actualizar
from app.application.use_cases.usuario.usuario_useCases.Eliminar import Eliminar

from app.adapters.inbound.api.dependencias.sesion import requerir_sesion

router = APIRouter(prefix="/usuarios", tags=["usuario"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/", dependencies=[Depends(requerir_sesion)])
def obtener_todos(registro: int | None = None, 
                nombre: str | None = None, 
                apellidos: str | None = None, 
                correo: str | None = None, 
                rol: str | None = None, 
                estado: str | None = None, 
                limite: int = Query(100, ge=1, le=500), 
                desplazamiento: int = Query(0, ge=0), 
                db=Depends(get_db)):
    filtros = {campo: valor for campo, valor in {
        "registro": registro,
        "nombre": nombre,
        "apellidos": apellidos,
        "correo": correo,
        "rol": rol,
        "estado": estado,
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

@router.get("/{registro}", dependencies=[Depends(requerir_sesion)])
def obtener_por_registro(registro: int, db=Depends(get_db)):
    try:
        return ObtenerPorRegistro(PostgresRepository(db)).ejecutar(registro)
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "Registro duplicado o relacion/restriccion invalida") from error

# El alta directa queda reservada al administrador; los clientes usan /registro.
def requerir_administrador(identidad=Depends(requerir_sesion)):
    if identidad.rol != 'administrador':raise HTTPException(403,'Solo el administrador puede crear usuarios directamente.')
    return identidad

@router.post("/", status_code=201)
def crear(request: UsuarioRequest, db=Depends(get_db), identidad=Depends(requerir_administrador)):
    try:
        return Crear(PostgresRepository(db)).ejecutar(**request.model_dump())
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "Registro duplicado o relacion/restriccion invalida") from error

@router.patch("/{registro}", dependencies=[Depends(requerir_sesion)])
def actualizar(registro: int, request: UsuarioRequestUpdate, db=Depends(get_db)):
    try:
        return Actualizar(PostgresRepository(db)).ejecutar(registro, request.model_dump(exclude_unset=True))
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "Registro duplicado o relacion/restriccion invalida") from error

@router.delete("/{registro}", dependencies=[Depends(requerir_sesion)])
def eliminar(registro: int, db=Depends(get_db)):
    try:
        return Eliminar(PostgresRepository(db)).ejecutar(registro)
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "Registro duplicado o relacion/restriccion invalida") from error
