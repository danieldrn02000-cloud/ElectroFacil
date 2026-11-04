from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


# El periodo y el motivo se validan también en el dominio; el autor viene de la sesión.
class RestriccionUsuarioRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    accion: Literal["suspender", "baja"]
    motivo: str = Field(min_length=1, max_length=2000)
    dias: int | None = Field(default=None, ge=1, le=30, strict=True)
