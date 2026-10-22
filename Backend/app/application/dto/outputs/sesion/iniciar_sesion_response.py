from datetime import datetime

from pydantic import BaseModel


class IniciarSesionResponse(BaseModel):
    mensaje: str
    usuario_registro: int
    rol: str
    tipo_sesion: str
    expira_en: datetime