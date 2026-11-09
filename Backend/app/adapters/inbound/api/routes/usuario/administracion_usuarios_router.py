from fastapi import APIRouter, Depends, Response
from app.adapters.inbound.api.dependencias.sesion import get_db_sesion, requerir_administrador
from app.adapters.inbound.api.routes.usuario.registro_router import ejecutar
from app.adapters.outbound.repositories.usuario.postgres_moderacion_repository import PostgresModeracionRepository
from app.adapters.outbound.miscelaneos.correo_resend import CorreoResend
from app.application.use_cases.usuario.usuario_useCases.ModerarUsuario import ModerarUsuario
from app.application.dto.schemas.usuario.restriccion_usuario_request import RestriccionUsuarioRequest
from app.application.dto.schemas.usuario.cambio_rol_request import CambioRolRequest


# Adaptación HTTP de las acciones administrativas: destinatario y autor se resuelven en el servidor.
router = APIRouter(prefix="/administracion/usuarios", tags=["moderación de usuarios"])

#se importa el caso de uso
def caso_moderacion(db=Depends(get_db_sesion)):
    return ModerarUsuario(PostgresModeracionRepository(db), CorreoResend())

#Se restringe el inicio de sesión al usuario seleccionado
@router.post("/{registro}/restriccion")
def restringir(registro: int, request: RestriccionUsuarioRequest, response: Response,
               actor=Depends(requerir_administrador), caso=Depends(caso_moderacion)):
    response.headers["Cache-Control"] = "no-store"
    return ejecutar(lambda: caso.ejecutar(registro, request.accion, actor, request.motivo, request.dias))

#permite anular bajas/suspensiones
@router.post("/{registro}/reactivar")
def reactivar(registro: int, response: Response, actor=Depends(requerir_administrador), caso=Depends(caso_moderacion)):
    response.headers["Cache-Control"] = "no-store"
    return ejecutar(lambda: caso.ejecutar(registro, "reactivar", actor))

#permite cerrar todas las sesiones activas de un usuario
@router.post("/{registro}/cerrar-sesiones")
def cerrar_sesiones(registro: int, response: Response, actor=Depends(requerir_administrador), caso=Depends(caso_moderacion)):
    response.headers["Cache-Control"] = "no-store"
    return ejecutar(lambda: caso.ejecutar(registro, "cerrar_sesiones", actor))

@router.patch('/{registro}/rol')
def cambiar_rol(registro: int, request: CambioRolRequest, response: Response,
                actor=Depends(requerir_administrador), caso=Depends(caso_moderacion)):
    response.headers['Cache-Control'] = 'no-store'
    return ejecutar(lambda: caso.cambiar_rol(registro, request.rol, actor))
