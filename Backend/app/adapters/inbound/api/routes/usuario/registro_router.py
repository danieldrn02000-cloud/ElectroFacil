import os
from datetime import timezone

from fastapi import APIRouter, Cookie, Depends, HTTPException, Response
from sqlalchemy.exc import IntegrityError

from app.adapters.inbound.api.dependencias.sesion import get_db_sesion
from app.adapters.outbound.repositories.usuario.postgres_registro_repository import PostgresRegistroRepository
from app.adapters.outbound.miscelaneos.correo_resend import CorreoResend
from app.application.use_cases.usuario.registro_UC.VerificarRegistro import VerificarRegistro
from app.application.dto.schemas.usuario.registro_request import SolicitudRegistro, ConfirmacionRegistro
from app.domain.entities.usuario.registro_pendiente import LimiteRegistro


# Composición de los adaptadores: HTTP no contiene las reglas de verificación.
def caso_registro(db=Depends(get_db_sesion)):
    try:
        return VerificarRegistro(
            PostgresRegistroRepository(db), CorreoResend(),
            os.getenv("REGISTRATION_CODE_SECRET", ""),
        )
    except RuntimeError as error:
        raise HTTPException(503, "El servicio de verificación no está configurado.") from error


def pendiente_cookie(registro_pendiente: str | None = Cookie(default=None)):
    if not registro_pendiente:
        raise HTTPException(400, "Completa el formulario de registro para solicitar un código.")
    return registro_pendiente


# Traducir errores de aplicación y de unicidad a respuestas públicas.
def ejecutar(operacion):
    try:
        return operacion()
    except LimiteRegistro as error:
        raise HTTPException(429, str(error)) from error
    except PermissionError as error:
        raise HTTPException(403, str(error)) from error
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    except IntegrityError as error:
        raise HTTPException(409, "El registro o correo ya está en uso. Revisa tus datos o inicia sesión.") from error


def segura():
    return os.getenv("AUTH_COOKIE_SECURE", "false").lower() == "true"


router = APIRouter(prefix="/registro", tags=["verificación de registro"])


@router.post("/solicitar", status_code=202)
def solicitar(request: SolicitudRegistro, response: Response, caso=Depends(caso_registro)):
    datos = request.model_dump()
    datos["password_hash"] = request.password_hash.get_secret_value()
    resultado, token = ejecutar(lambda: caso.solicitar(datos))
    
    # Cookie HttpOnly compatible con /registro y el proxy /api de Vite.
    response.set_cookie(
        "registro_pendiente", token, httponly=True, secure=segura(),
        samesite="lax", path="/", max_age=3600,
    )
    response.headers["Cache-Control"] = "no-store"
    return resultado


@router.get("/pendiente")
def obtener(response: Response, token=Depends(pendiente_cookie), caso=Depends(caso_registro)):
    response.headers["Cache-Control"] = "no-store"
    return ejecutar(lambda: caso.obtener(token))


@router.post("/reenviar")
def reenviar(response: Response, token=Depends(pendiente_cookie), caso=Depends(caso_registro)):
    response.headers["Cache-Control"] = "no-store"
    return ejecutar(lambda: caso.reenviar(token))


@router.post("/confirmar", status_code=201)
def confirmar(request: ConfirmacionRegistro, response: Response, token=Depends(pendiente_cookie), caso=Depends(caso_registro)):
    resultado, sesion = ejecutar(lambda: caso.confirmar(token, request.codigo))

    response.set_cookie(
        "sesion", sesion, httponly=True, secure=segura(), samesite="lax", path="/",
        expires=resultado["expira_en"].astimezone(timezone.utc),
    )
    
    response.delete_cookie("registro_pendiente", path="/")
    response.headers["Cache-Control"] = "no-store"
    return {"mensaje": "Cuenta verificada y sesión iniciada", **resultado}
