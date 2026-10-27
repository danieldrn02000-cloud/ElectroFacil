from pydantic import BaseModel, ConfigDict, SecretStr
from typing import Literal

class IniciarSesionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    usuario_registro:int
    password:SecretStr
    # Sin elección explícita, el caso de uso determina el tipo por el rol real.
    tipo_sesion: Literal["cliente", "personal"] | None = None
