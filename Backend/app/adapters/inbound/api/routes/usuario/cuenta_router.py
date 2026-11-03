import os
from fastapi import APIRouter, Cookie, Depends, HTTPException, Response

from app.adapters.inbound.api.dependencias.sesion import get_db_sesion, requerir_sesion, requerir_administrador
from app.adapters.inbound.api.routes.usuario.registro_router import ejecutar, segura
from app.adapters.outbound.repositories.usuario.postgres_cuenta_repository import PostgresCuentaRepository
from app.adapters.outbound.miscelaneos.correo_resend import CorreoResend
from app.application.use_cases.usuario.cuenta_UC.GestionarCuenta import GestionarCuenta
from app.application.dto.schemas.usuario.cuenta_request import AltaUsuarioRequest, RecuperarRequest, NuevaPasswordRequest, CambiarPasswordRequest
from app.application.dto.schemas.usuario.registro_request import ConfirmacionRegistro


# Composición de puertos y adaptación HTTP; las contraseñas nunca se devuelven al cliente.
router = APIRouter(prefix="/cuenta", tags=["seguridad de cuenta"])


def caso_cuenta(db=Depends(get_db_sesion)):
    try:
        return GestionarCuenta(PostgresCuentaRepository(db), CorreoResend(), os.getenv("REGISTRATION_CODE_SECRET", ""))
    except RuntimeError as error:
        raise HTTPException(503, "El servicio de verificación no está configurado.") from error


def pendiente(cuenta_pendiente: str | None = Cookie(default=None)):
    if not cuenta_pendiente:
        raise HTTPException(400, "Solicita un código antes de continuar.")
    return cuenta_pendiente


def autorizacion(recuperacion_password: str | None = Cookie(default=None)):
    if not recuperacion_password:
        raise HTTPException(400, "Valida el código de recuperación antes de cambiar la contraseña.")
    return recuperacion_password


def cookie(response, nombre, token, duracion):
    response.set_cookie(nombre, token, httponly=True, secure=segura(), samesite="lax", path="/", max_age=duracion)
    response.headers["Cache-Control"] = "no-store"


# Alta: el destinatario y la autoridad proceden exclusivamente de la sesión del administrador.
@router.post("/alta/solicitar", status_code=202)
def solicitar_alta(request: AltaUsuarioRequest, response: Response, actor=Depends(requerir_administrador), caso=Depends(caso_cuenta)):
    datos = request.model_dump()
    datos["password_hash"] = request.password_hash.get_secret_value()
    resultado, token = ejecutar(lambda: caso.solicitar_alta(datos, actor))
    cookie(response, "cuenta_pendiente", token, 3600)
    return resultado


@router.get("/alta/pendiente")
def obtener_alta(response: Response, token=Depends(pendiente), actor=Depends(requerir_administrador), caso=Depends(caso_cuenta)):
    response.headers["Cache-Control"] = "no-store"
    return ejecutar(lambda: caso.obtener(token, "alta_usuario", actor))


@router.post("/alta/reenviar")
def reenviar_alta(response: Response, token=Depends(pendiente), actor=Depends(requerir_administrador), caso=Depends(caso_cuenta)):
    response.headers["Cache-Control"] = "no-store"
    return ejecutar(lambda: caso.reenviar(token, "alta_usuario", actor))


@router.post("/alta/confirmar", status_code=201)
def confirmar_alta(request: ConfirmacionRegistro, response: Response, token=Depends(pendiente), actor=Depends(requerir_administrador), caso=Depends(caso_cuenta)):
    resultado = ejecutar(lambda: caso.confirmar_alta(token, request.codigo, actor))
    response.delete_cookie("cuenta_pendiente", path="/")
    response.headers["Cache-Control"] = "no-store"
    return resultado


# Recuperación pública: primero probar el correo; después autorizar una sola actualización.
@router.post("/recuperacion/solicitar", status_code=202)
def solicitar_recuperacion(request: RecuperarRequest, response: Response, caso=Depends(caso_cuenta)):
    resultado, token = ejecutar(lambda: caso.solicitar_recuperacion(request.registro))
    cookie(response, "cuenta_pendiente", token, 3600)
    response.delete_cookie("recuperacion_password", path="/")
    return resultado


@router.get("/recuperacion/pendiente")
def obtener_recuperacion(response: Response, token=Depends(pendiente), caso=Depends(caso_cuenta)):
    response.headers["Cache-Control"] = "no-store"
    return ejecutar(lambda: caso.obtener(token, "recuperar_password"))


@router.post("/recuperacion/reenviar")
def reenviar_recuperacion(response: Response, token=Depends(pendiente), caso=Depends(caso_cuenta)):
    response.headers["Cache-Control"] = "no-store"
    return ejecutar(lambda: caso.reenviar(token, "recuperar_password"))


@router.post("/recuperacion/verificar")
def verificar_recuperacion(request: ConfirmacionRegistro, response: Response, token=Depends(pendiente), caso=Depends(caso_cuenta)):
    prueba = ejecutar(lambda: caso.verificar_recuperacion(token, request.codigo))
    cookie(response, "recuperacion_password", prueba, 600)
    return {"verificado": True}


@router.get("/recuperacion/autorizacion")
def obtener_autorizacion(response: Response, token=Depends(autorizacion), caso=Depends(caso_cuenta)):
    response.headers["Cache-Control"] = "no-store"
    return ejecutar(lambda: caso.obtener_autorizacion(token))


@router.post("/recuperacion/restablecer")
def restablecer(request: NuevaPasswordRequest, response: Response, token=Depends(autorizacion), caso=Depends(caso_cuenta)):
    resultado, sesion = ejecutar(lambda: caso.restablecer(token, request.nueva.get_secret_value()))
    response.set_cookie("sesion", sesion, httponly=True, secure=segura(), samesite="lax", path="/", expires=resultado["expira_en"])
    response.delete_cookie("cuenta_pendiente", path="/")
    response.delete_cookie("recuperacion_password", path="/")
    response.headers["Cache-Control"] = "no-store"
    return resultado


@router.delete("/recuperacion")
def cancelar_recuperacion(response: Response):
    response.delete_cookie("cuenta_pendiente", path="/")
    response.delete_cookie("recuperacion_password", path="/")
    response.headers["Cache-Control"] = "no-store"
    return {"mensaje": "Recuperación cancelada."}


# Cambio autenticado: comprobar contraseña actual y conservar solo la sesión que lo realiza.
@router.patch("/password")
def cambiar_password(request: CambiarPasswordRequest, response: Response, actor=Depends(requerir_sesion), sesion: str | None = Cookie(default=None), caso=Depends(caso_cuenta)):
    response.headers["Cache-Control"] = "no-store"
    return ejecutar(lambda: caso.cambiar_password(actor.registro, request.actual.get_secret_value(), request.nueva.get_secret_value(), sesion))
