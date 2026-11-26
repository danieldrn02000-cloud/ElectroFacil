import os
from fastapi import APIRouter, Cookie, Depends, HTTPException, Response

from app.adapters.inbound.api.dependencias.sesion import get_db_sesion, requerir_sesion, requerir_administrador
from app.adapters.inbound.api.routes.usuario.registro_router import ejecutar, segura
from app.adapters.outbound.repositories.usuario.postgres_cuenta_repository import PostgresCuentaRepository
from app.adapters.outbound.miscelaneos.correo_resend import CorreoResend
from app.application.use_cases.usuario.cuenta_UC.GestionarCuenta import GestionarCuenta
from app.application.dto.schemas.usuario.cuenta_request import AltaUsuarioRequest, RecuperarRequest, NuevaPasswordRequest, CambiarPasswordRequest
from app.application.dto.schemas.usuario.registro_request import ConfirmacionRegistro


#Recibe las peticiones HTTP relacionadas con altas administrativas y contraseñas, comprueba los requisitos de acceso y entrega respuestas al front.
router = APIRouter(prefix="/cuenta", tags=["seguridad de cuenta"])

#contruye GestionarCuenta con el respositorio, el adaptador resend y el secreto del servidor
def caso_cuenta(db=Depends(get_db_sesion)):
    try:
        return GestionarCuenta(PostgresCuentaRepository(db), CorreoResend(), os.getenv("REGISTRATION_CODE_SECRET", ""))
    except RuntimeError as error:
        raise HTTPException(503, "El servicio de verificación no está configurado.") from error

#obtine la cookie de la solicitud y la valida; si no existe, lanza un error 400
def pendiente(cuenta_pendiente: str | None = Cookie(default=None)):
    if not cuenta_pendiente:
        raise HTTPException(400, "Solicita un código antes de continuar.")
    return cuenta_pendiente

#obtiene la autorizacion creada después de verificar el código de recuperación; si no existe, lanza un error 400
def autorizacion(recuperacion_password: str | None = Cookie(default=None)):
    if not recuperacion_password:
        raise HTTPException(400, "Valida el código de recuperación antes de cambiar la contraseña.")
    return recuperacion_password

#Guarda una cookie HttpOnly con el token y la duración especificada; agrega encabezado para evitar cacheo
def cookie(response, nombre, token, duracion):
    response.set_cookie(nombre, token, httponly=True, secure=segura(), samesite="lax", path="/", max_age=duracion)
    response.headers["Cache-Control"] = "no-store"

#ALTAS ADMINISTRATIVAS
#Recibe los datos del nuevo usuario
@router.post("/alta/solicitar", status_code=202)
def solicitar_alta(request: AltaUsuarioRequest, response: Response, actor=Depends(requerir_administrador), caso=Depends(caso_cuenta)):
    #preparacion de solicitud
    datos = request.model_dump()
    datos["password_hash"] = request.password_hash.get_secret_value()
    #envia el codigo al admin
    resultado, token = ejecutar(lambda: caso.solicitar_alta(datos, actor))
    cookie(response, "cuenta_pendiente", token, 3600)
    return resultado

#permite recuperar la información al recargar la pantalla
@router.get("/alta/pendiente")
def obtener_alta(response: Response, token=Depends(pendiente), actor=Depends(requerir_administrador), caso=Depends(caso_cuenta)):
    response.headers["Cache-Control"] = "no-store"
    return ejecutar(lambda: caso.obtener(token, "alta_usuario", actor))

#solicita otro codigo respetando los límites de tiempo; si ya fue confirmado, lanza un error 400
@router.post("/alta/reenviar")
def reenviar_alta(response: Response, token=Depends(pendiente), actor=Depends(requerir_administrador), caso=Depends(caso_cuenta)):
    response.headers["Cache-Control"] = "no-store"
    return ejecutar(lambda: caso.reenviar(token, "alta_usuario", actor))

#valida el codigo y crea el usuario con el rol indicado; si ya fue confirmado, lanza un error 400
@router.post("/alta/confirmar", status_code=201)
def confirmar_alta(request: ConfirmacionRegistro, response: Response, token=Depends(pendiente), actor=Depends(requerir_administrador), caso=Depends(caso_cuenta)):
    resultado = ejecutar(lambda: caso.confirmar_alta(token, request.codigo, actor))
    response.delete_cookie("cuenta_pendiente", path="/", secure=True, httponly=True, samesite="lax")
    response.headers["Cache-Control"] = "no-store"
    return resultado


#RECUPERACION DE CONTRASEÑA
@router.post("/recuperacion/solicitar", status_code=202)
def solicitar_recuperacion(request: RecuperarRequest, response: Response, caso=Depends(caso_cuenta)):
    #identifica el registro y solicita el envio del codigo al correo del usuario; si ya fue confirmado, lanza un error 400
    resultado, token = ejecutar(lambda: caso.solicitar_recuperacion(request.registro))
    #guarda la cookie con el token de la solicitud y la duración de 1 hora, despues borra la cookie de recuperación anterior si existía
    cookie(response, "cuenta_pendiente", token, 3600) 
    response.delete_cookie("recuperacion_password", path="/", secure=True, httponly=True, samesite="lax")
    return resultado

#Permite reccuperar la información al recargar la pantalla; si ya fue confirmado, lanza un error 400
@router.get("/recuperacion/pendiente")
def obtener_recuperacion(response: Response, token=Depends(pendiente), caso=Depends(caso_cuenta)):
    response.headers["Cache-Control"] = "no-store"
    return ejecutar(lambda: caso.obtener(token, "recuperar_password"))

#permite reenviar el codigo de recuperación respetando los límites de tiempo; si ya fue confirmado, lanza un error 400
@router.post("/recuperacion/reenviar")
def reenviar_recuperacion(response: Response, token=Depends(pendiente), caso=Depends(caso_cuenta)):
    response.headers["Cache-Control"] = "no-store"
    return ejecutar(lambda: caso.reenviar(token, "recuperar_password"))

#valida el codigo y guarda una autorización temporal para cambiar la contraseña; si ya fue confirmado, lanza un error 400
@router.post("/recuperacion/verificar")
def verificar_recuperacion(request: ConfirmacionRegistro, response: Response, token=Depends(pendiente), caso=Depends(caso_cuenta)):
    prueba = ejecutar(lambda: caso.verificar_recuperacion(token, request.codigo))
    cookie(response, "recuperacion_password", prueba, 600)
    return {"verificado": True}

#comprueba que la autorizacion siga vigente
@router.get("/recuperacion/autorizacion")
def obtener_autorizacion(response: Response, token=Depends(autorizacion), caso=Depends(caso_cuenta)):
    response.headers["Cache-Control"] = "no-store"
    return ejecutar(lambda: caso.obtener_autorizacion(token))

#recibe la nueva contraseña
@router.post("/recuperacion/restablecer")
def restablecer(request: NuevaPasswordRequest, response: Response, token=Depends(autorizacion), caso=Depends(caso_cuenta)):
    resultado, sesion = ejecutar(lambda: caso.restablecer(token, request.password_confirmada()))

    #actualiza la cuenta
    response.set_cookie("sesion", sesion, httponly=True, secure=segura(), samesite="lax", path="/", expires=resultado["expira_en"])
    response.delete_cookie("cuenta_pendiente", path="/", secure=True, httponly=True, samesite="lax")
    response.delete_cookie("recuperacion_password", path="/", secure=True, httponly=True, samesite="lax")
    response.headers["Cache-Control"] = "no-store"
    return resultado

#elimina las cookies del flujo al cancelar 
@router.delete("/recuperacion")
def cancelar_recuperacion(response: Response):
    response.delete_cookie("cuenta_pendiente", path="/", secure=True, httponly=True, samesite="lax")
    response.delete_cookie("recuperacion_password", path="/", secure=True, httponly=True, samesite="lax")
    response.headers["Cache-Control"] = "no-store"
    return {"mensaje": "Recuperación cancelada."}

# Cambio autenticado: comprobar contraseña actual y conservar solo la sesión que lo realiza.
@router.patch("/password")
def cambiar_password(request: CambiarPasswordRequest, response: Response, actor=Depends(requerir_sesion), sesion: str | None = Cookie(default=None), caso=Depends(caso_cuenta)):
    response.headers["Cache-Control"] = "no-store"
    return ejecutar(lambda: caso.cambiar_password(actor.registro, request.actual.get_secret_value(), request.password_confirmada(), sesion))
