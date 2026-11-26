from datetime import timezone
from fastapi import APIRouter, Cookie, Depends, HTTPException, Response
from app.adapters.inbound.api.dependencias.sesion import get_db_sesion as get_db, requerir_sesion
from app.application.dto.outputs.sesion.mi_sesion_response import MiSesionResponse
from app.application.dto.outputs.sesion.resultado_mi_sesion import ResultadoMiSesion
from app.application.use_cases.usuario.sesiones_usuario_UC.CerrarMiSesion import CerrarMiSesion
from app.adapters.outbound.repositories.usuario.postgres_sesiones_usuarios_repository import PostgresRepository
from app.adapters.outbound.repositories.usuario.postgres_usuario_repository import PostgresRepository as UsuarioPostgresRepository

router = APIRouter(prefix="/sesiones_usuarios", tags=["sesiones_usuarios"])

@router.get("/mi_sesion", response_model=MiSesionResponse)
def obtener_mi_sesion(perfil: ResultadoMiSesion = Depends(requerir_sesion)):
    return perfil

@router.post("/cerrar_sesion", status_code=204)
def cerrar_mi_sesion(response: Response, sesion: str | None = Cookie(default=None), db=Depends(get_db)):
    CerrarMiSesion(PostgresRepository(db)).ejecutar(sesion)
    response.delete_cookie("sesion", path="/", httponly=True, secure=True, samesite="lax")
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
        "secure": True,  # Las cookies de autenticación se envían únicamente por HTTPS.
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
