from fastapi import Depends, HTTPException

from app.adapters.inbound.api.dependencias.sesion import requerir_sesion
from app.domain.policies.permisos_sugerencias import autorizar_envio_sugerencia, autorizar_lectura_sugerencias


# Adaptación de permisos a HTTP: el rol siempre procede de la sesión del backend.
def requerir_cliente_sugerencias(identidad=Depends(requerir_sesion)):
    try:
        autorizar_envio_sugerencia(identidad.rol)
    except PermissionError as error:
        raise HTTPException(403, str(error)) from error
    return identidad


def requerir_administrador_sugerencias(identidad=Depends(requerir_sesion)):
    try:
        autorizar_lectura_sugerencias(identidad.rol)
    except PermissionError as error:
        raise HTTPException(403, str(error)) from error
    return identidad
