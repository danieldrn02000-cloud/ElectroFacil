from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from app.infrastructure.database.database import SessionLocal
from app.adapters.outbound.repositories.usuario.postgres_usuario_repository import PostgresRepository
from app.application.dto.schemas.usuario.usuario_request import UsuarioRequest
from app.application.dto.schemas.usuario.usuario_request_update import UsuarioRequestUpdate
from app.application.use_cases.usuario.usuario_useCases.ObtenerPorRegistro import ObtenerPorRegistro
from app.application.use_cases.usuario.usuario_useCases.ObtenerTodos import ObtenerTodos
from app.application.use_cases.usuario.usuario_useCases.Actualizar import Actualizar
from app.application.use_cases.usuario.usuario_useCases.Eliminar import Eliminar

from app.adapters.inbound.api.dependencias.sesion import requerir_sesion, requerir_administrador

router = APIRouter(prefix="/usuarios", tags=["usuario"])

# Los hashes se utilizan dentro de los casos de uso, nunca en respuestas HTTP.
def respuesta_usuario(usuario):
    return {campo: valor for campo, valor in vars(usuario).items() if campo != "password_hash"}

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
        return [respuesta_usuario(u) for u in ObtenerTodos(PostgresRepository(db)).ejecutar(limite, desplazamiento, filtros)]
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
        return respuesta_usuario(ObtenerPorRegistro(PostgresRepository(db)).ejecutar(registro))
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "Registro duplicado o relacion/restriccion invalida") from error

# El administrador también debe validar el código enviado a su propio correo.
@router.post("/", status_code=409, deprecated=True)
def crear(request: UsuarioRequest, db=Depends(get_db), identidad=Depends(requerir_administrador)):
    raise HTTPException(409, "El alta requiere verificar un código. Usa /cuenta/alta/solicitar y /cuenta/alta/confirmar.")

@router.patch("/{registro}", dependencies=[Depends(requerir_administrador)])
def actualizar(registro: int, request: UsuarioRequestUpdate, db=Depends(get_db)):
    if "password_hash" in request.model_fields_set:
        raise HTTPException(400, "Usa el cambio de contraseña con la contraseña actual o la recuperación por correo.")
    try:
        return respuesta_usuario(Actualizar(PostgresRepository(db)).ejecutar(registro, request.model_dump(exclude_unset=True)))
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "Registro duplicado o relacion/restriccion invalida") from error

@router.delete("/{registro}", dependencies=[Depends(requerir_administrador)])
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
