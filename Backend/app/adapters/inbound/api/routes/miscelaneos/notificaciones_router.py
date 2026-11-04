from fastapi import APIRouter, Depends, HTTPException, Query
from app.infrastructure.database.database import SessionLocal
from app.application.dto.schemas.miscelaneos.notificaciones_request import NotificacionRequest as Request
from app.adapters.outbound.repositories.miscelaneos.postgres_notificaciones_repository import PostgresRepository
from app.application.use_cases.miscelaneos.notificaciones_UC.Crear import Crear
from app.application.use_cases.miscelaneos.notificaciones_UC.ObtenerPorId import ObtenerPorId
from app.application.use_cases.miscelaneos.notificaciones_UC.ObtenerTodos import ObtenerTodos
from app.adapters.inbound.api.dependencias.sesion import requerir_personal
from app.adapters.inbound.api.routes.usuario.cuenta_router import caso_cuenta
from app.adapters.inbound.api.routes.usuario.registro_router import ejecutar
from app.adapters.inbound.api.routes.usuario.administracion_usuarios_router import caso_moderacion

router = APIRouter(prefix="/notificaciones", tags=["notificaciones"], dependencies=[Depends(requerir_personal)])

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
    valores.pop("clave_evento", None)
    valores.pop("contexto", None)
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
            tipo=request.tipo,
            destinatario=request.destinatario,
            clave_evento=request.clave_evento,
        ))
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

from app.application.use_cases.miscelaneos.notificaciones_UC.RegistrarResultadoIntento import RegistrarResultadoIntento
from app.application.dto.schemas.miscelaneos.notificaciones_registrarresultadointento_request import NotificacionRegistrarResultadoIntentoRequest

@router.patch("/{id}/registrarresultadointento")
def registrarresultadointento(id: int, request: NotificacionRegistrarResultadoIntentoRequest, db=Depends(get_db)):
    try:
        return respuesta(RegistrarResultadoIntento(PostgresRepository(db)).ejecutar(id, enviado=request.enviado, error=request.error))
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

@router.patch("/{id}/reintentar")
def reintentar(id: int, actor=Depends(requerir_personal), caso=Depends(caso_cuenta), moderacion=Depends(caso_moderacion)):
    tipo = ejecutar(lambda: moderacion.tipo_notificacion(id))
    if tipo in {"suspension_usuario", "baja_usuario"}:
        return ejecutar(lambda: moderacion.reintentar(id, actor))
    return ejecutar(lambda: caso.reintentar_notificacion(id, actor))

from app.application.use_cases.miscelaneos.notificaciones_UC.ObtenerPorUsuario import ObtenerPorUsuario

@router.get("/buscar/usuario_registro/{usuario_registro}")
def obtenerporusuario(usuario_registro: int, limite: int = Query(100, ge=1, le=500), desplazamiento: int = Query(0, ge=0), db=Depends(get_db)):
    return [respuesta(e) for e in ObtenerPorUsuario(PostgresRepository(db)).ejecutar(usuario_registro, limite, desplazamiento)]

from app.application.use_cases.miscelaneos.notificaciones_UC.ObtenerPendientes import ObtenerPendientes

@router.get("/buscar/pendientes")
def obtenerpendientes(limite: int = Query(100, ge=1, le=500), desplazamiento: int = Query(0, ge=0), db=Depends(get_db)):
    return [respuesta(e) for e in ObtenerPendientes(PostgresRepository(db)).ejecutar(limite, desplazamiento)]
