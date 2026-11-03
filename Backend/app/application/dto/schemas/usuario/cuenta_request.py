from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, SecretStr
from app.application.dto.schemas.usuario.registro_request import SolicitudRegistro


# DTO cerrados: identidad del administrador y destinatario de recuperación vienen del servidor.
class AltaUsuarioRequest(SolicitudRegistro):
    rol: Literal["cliente", "trabajador", "administrador"]
    registro: int = Field(gt=0, le=2147483647)


class RecuperarRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    registro: int = Field(gt=0, le=2147483647)


class NuevaPasswordRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    nueva: SecretStr = Field(min_length=8, max_length=128)


class CambiarPasswordRequest(NuevaPasswordRequest):
    actual: SecretStr = Field(min_length=1, max_length=128)
