from fastapi import APIRouter, Depends, HTTPException, Query
from app.infrastructure.database.database import SessionLocal
from app.application.dto.schemas.usuario.sesiones_usuarios_request import SesionUsuarioRequest as Request
from app.adapters.outbound.repositories.usuario.postgres_sesiones_usuarios_repository import PostgresRepository
from app.application.use_cases.usuario.sesiones_usuario_UC.Crear import Crear
from app.application.use_cases.usuario.sesiones_usuario_UC.ObtenerPorId import ObtenerPorId
from app.application.use_cases.usuario.sesiones_usuario_UC.ObtenerTodos import ObtenerTodos

router = APIRouter(prefix="/sesiones_usuarios", tags=["sesiones_usuarios"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def respuesta(entidad):
    if entidad is None:
        raise HTTPException(status_code=404, detail="Registro no encontrado")
    valores = vars(entidad).copy()
    valores.pop("token_hash", None)
    return valores

@router.get("/")
def obtener_todo(limite: int = Query(100, ge=1, le=500), desplazamiento: int = Query(0, ge=0), db=Depends(get_db)):
    return [respuesta(e) for e in ObtenerTodos(PostgresRepository(db)).ejecutar(limite, desplazamiento)]

@router.get("/{id}")
def obtener(id: int, db=Depends(get_db)):
    return respuesta(ObtenerPorId(PostgresRepository(db)).ejecutar(id))

@router.post("/", status_code=201)
def crear(request: Request, db=Depends(get_db)):
    try:
        return respuesta(Crear(PostgresRepository(db)).ejecutar(
            usuario_registro=request.usuario_registro,
            token_hash=request.token_hash,
            expira_en=request.expira_en,
            tipo_sesion=request.tipo_sesion,
        ))
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

from app.application.use_cases.usuario.sesiones_usuario_UC.ActualizarActividad import ActualizarActividad

@router.patch("/{id}/actualizaractividad")
def actualizaractividad(id: int, db=Depends(get_db)):
    try:
        return respuesta(ActualizarActividad(PostgresRepository(db)).ejecutar(id))
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

from app.application.use_cases.usuario.sesiones_usuario_UC.Revocar import Revocar

@router.delete("/{id}")
def revocar(id: int, db=Depends(get_db)):
    try:
        return respuesta(Revocar(PostgresRepository(db)).ejecutar(id))
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

from app.application.use_cases.usuario.sesiones_usuario_UC.ObtenerPorUsuario import ObtenerPorUsuario

@router.get("/buscar/usuario_registro/{usuario_registro}")
def obtenerporusuario(usuario_registro: int, limite: int = Query(100, ge=1, le=500), desplazamiento: int = Query(0, ge=0), db=Depends(get_db)):
    return [respuesta(e) for e in ObtenerPorUsuario(PostgresRepository(db)).ejecutar(usuario_registro, limite, desplazamiento)]

from app.application.use_cases.usuario.sesiones_usuario_UC.RevocarTodasDelUsuario import RevocarTodasDelUsuario

@router.delete("/usuario/{usuario_registro}/sesiones")
def revocar_todas(usuario_registro: int, db=Depends(get_db)):
    return {"revocadas": RevocarTodasDelUsuario(PostgresRepository(db)).ejecutar(usuario_registro)}

#inicio de sesion:
from app.application.dto.schemas.usuario.iniciar_sesion_request import IniciarSesionRequest
from app.application.use_cases.usuario.sesiones_usuario_UC.iniciarSesion import IniciarSesion
from app.adapters.outbound.repositories.usuario.postgres_usuario_repository import PostgresRepository as usuarioRepository
@router.post("/{iniciar_sesion}")
def iniciarSesion(request: IniciarSesionRequest, db=Depends(get_db)):
    try:
        return IniciarSesion(PostgresRepository(db), db).ejecutar(**request.model_dump())
    except ValueError as error:
            raise HTTPException(status_code=400, detail=str(error)) from error
