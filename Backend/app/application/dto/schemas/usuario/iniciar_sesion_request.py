from pydantic import BaseModel, ConfigDict, SecretStr

class IniciarSesionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    usuario_registro:int
    password:SecretStr
    # Sin elección explícita, el caso de uso determina el tipo por el rol real.
    tipo_sesion: str | None = None
