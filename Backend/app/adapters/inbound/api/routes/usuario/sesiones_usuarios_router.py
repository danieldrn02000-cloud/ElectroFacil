from fastapi import APIRouter, Cookie, Depends, HTTPException, Query, Response
from app.infrastructure.database.database import SessionLocal
from app.application.dto.schemas.usuario.sesiones_usuarios_request import SesionUsuarioRequest as Request
from app.adapters.outbound.repositories.usuario.postgres_sesiones_usuarios_repository import PostgresRepository
from app.adapters.outbound.repositories.usuario.postgres_usuario_repository import PostgresRepository as UsuarioPostgresRepository
from app.application.use_cases.usuario.sesiones_usuario_UC.ObtenerPorId import ObtenerPorId
from app.application.use_cases.usuario.sesiones_usuario_UC.ObtenerTodos import ObtenerTodos
from app.application.dto.outputs.sesion.mi_sesion_response import MiSesionResponse
from app.application.dto.outputs.sesion.resultado_mi_sesion import ResultadoMiSesion
from app.adapters.inbound.api.dependencias.sesion import requerir_sesion, requerir_administrador
from app.adapters.inbound.api.routes.usuario.administracion_usuarios_router import caso_moderacion
from app.adapters.inbound.api.routes.usuario.registro_router import ejecutar
from app.application.use_cases.usuario.sesiones_usuario_UC.CerrarMiSesion import CerrarMiSesion
from app.application.use_cases.usuario.sesiones_usuario_UC.AutenticarSesion import AutenticarSesion, SesionNoValida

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

@router.get("/", dependencies=[Depends(requerir_sesion)])
def obtener_todo(limite: int = Query(100, ge=1, le=500), desplazamiento: int = Query(0, ge=0), db=Depends(get_db)):
    return [respuesta(e) for e in ObtenerTodos(PostgresRepository(db)).ejecutar(limite, desplazamiento)]

# Perfil autenticado: la ruta fija debe preceder a la ruta dinámica /{id}.
@router.get("/mi_sesion", response_model=MiSesionResponse)
def obtener_mi_sesion(perfil: ResultadoMiSesion = Depends(requerir_sesion)):
    return perfil


# Comprobación en segundo plano: no inventar actividad por mantener una pestaña abierta.
@router.get("/vigencia")
def comprobar_vigencia(response: Response, sesion: str | None = Cookie(default=None), db=Depends(get_db)):
    response.headers["Cache-Control"] = "no-store"
    try:
        AutenticarSesion(UsuarioPostgresRepository(db), PostgresRepository(db)).ejecutar(sesion, actualizar_actividad=False)
    except SesionNoValida as error:
        raise HTTPException(401, str(error), headers={"Cache-Control": "no-store"}) from error
    return {"vigente": True}


@router.get("/{id}", dependencies=[Depends(requerir_sesion)])
def obtener(id: int, db=Depends(get_db)):
    return respuesta(ObtenerPorId(PostgresRepository(db)).ejecutar(id))

@router.post("/", status_code=409, deprecated=True, dependencies=[Depends(requerir_sesion)])
def crear(request: Request, db=Depends(get_db)):
    # Las sesiones se emiten al autenticar, verificar registro o completar recuperación.
    raise HTTPException(409, "Las sesiones no se crean directamente. Inicia sesión con tus credenciales.")

from app.application.use_cases.usuario.sesiones_usuario_UC.ActualizarActividad import ActualizarActividad

@router.patch("/{id}/actualizaractividad", dependencies=[Depends(requerir_sesion)])
def actualizaractividad(id: int, db=Depends(get_db)):
    try:
        return respuesta(ActualizarActividad(PostgresRepository(db)).ejecutar(id))
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

from app.application.use_cases.usuario.sesiones_usuario_UC.Revocar import Revocar

@router.delete("/{id}", dependencies=[Depends(requerir_administrador)])
def revocar(id: int, db=Depends(get_db)):
    try:
        return respuesta(Revocar(PostgresRepository(db)).ejecutar(id))
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

from app.application.use_cases.usuario.sesiones_usuario_UC.ObtenerPorUsuario import ObtenerPorUsuario

@router.get("/buscar/usuario_registro/{usuario_registro}", dependencies=[Depends(requerir_sesion)])
def obtenerporusuario(usuario_registro: int, limite: int = Query(100, ge=1, le=500), desplazamiento: int = Query(0, ge=0), db=Depends(get_db)):
    return [respuesta(e) for e in ObtenerPorUsuario(PostgresRepository(db)).ejecutar(usuario_registro, limite, desplazamiento)]

@router.delete("/usuario/{usuario_registro}/sesiones")
def revocar_todas(usuario_registro: int, actor=Depends(requerir_administrador), caso=Depends(caso_moderacion)):
    resultado = ejecutar(lambda: caso.ejecutar(usuario_registro, "cerrar_sesiones", actor))
    return {"revocadas": resultado["sesiones_revocadas"]}

#inicio de sesion:
from datetime import timezone

# Cerrar la sesión real evita que se restaure de nuevo al recargar el navegador.
@router.post("/cerrar_sesion", status_code=204)
def cerrar_mi_sesion(response: Response, sesion: str | None = Cookie(default=None), db=Depends(get_db)):
    CerrarMiSesion(PostgresRepository(db)).ejecutar(sesion)
    response.delete_cookie("sesion", path="/", httponly=True, secure=False, samesite="lax")
    response.status_code = 204
    return response

from app.application.dto.schemas.usuario.iniciar_sesion_request import IniciarSesionRequest
from app.application.use_cases.usuario.sesiones_usuario_UC.iniciarSesion import (
    IniciarSesion,
    CredencialesInvalidas,
)
from app.application.dto.outputs.sesion.iniciar_sesion_response import IniciarSesionResponse
@router.post("/iniciar_sesion", response_model=IniciarSesionResponse)
def iniciar_sesion(
    request: IniciarSesionRequest,
    response: Response,
    db=Depends(get_db),
):
    try:
        resultado = IniciarSesion(
            usuarios=UsuarioPostgresRepository(db),
            sesiones=PostgresRepository(db),
        ).ejecutar(
            usuario_registro=request.usuario_registro,
            password=request.password.get_secret_value(),
            tipo_sesion=request.tipo_sesion,
        )
    except CredencialesInvalidas as error:
        raise HTTPException(
            status_code=401,
            detail=str(error),
        ) from error
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

#preparamos la cookie:
    opciones_cookie = {
        "key": "sesion",
        "value": resultado.token,
        "httponly": True,  #Js no puede leer la cookie
        "secure": False,  # False únicamente en desarrollo local con HTTP.
        "samesite": "lax",
        "path": "/",
    }

    # Cliente y personal: expiración fija para ambas cookies persistentes.
    # PostgreSQL puede devolver otra implementación de tzinfo para UTC.
    opciones_cookie["expires"] = resultado.expira_en.astimezone(timezone.utc)

    response.set_cookie(**opciones_cookie)

    #esto recibe react, no contiene la contraseña, su hash ni el token
    return IniciarSesionResponse(
        mensaje="Sesion iniciada",
        usuario_registro=resultado.usuario_registro,
        rol= resultado.rol,
        tipo_sesion = resultado.tipo_sesion,
        expira_en = resultado.expira_en
    )
