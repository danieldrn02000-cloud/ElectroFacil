from fastapi import APIRouter, Depends
from app.adapters.inbound.api.dependencias.sesion import requerir_personal
from app.adapters.inbound.api.routes.usuario.cuenta_router import caso_cuenta
from app.adapters.inbound.api.routes.usuario.registro_router import ejecutar
from app.adapters.inbound.api.routes.usuario.administracion_usuarios_router import caso_moderacion

router = APIRouter(prefix="/notificaciones", tags=["notificaciones"], dependencies=[Depends(requerir_personal)])

@router.patch("/{id}/reintentar")
def reintentar(id: int, actor=Depends(requerir_personal), caso=Depends(caso_cuenta), moderacion=Depends(caso_moderacion)):
    tipo = ejecutar(lambda: moderacion.tipo_notificacion(id))
    if tipo in {"suspension_usuario", "baja_usuario"}:
        return ejecutar(lambda: moderacion.reintentar(id, actor))
    return ejecutar(lambda: caso.reintentar_notificacion(id, actor))
