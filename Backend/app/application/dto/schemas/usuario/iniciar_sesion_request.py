from pydantic import BaseModel, ConfigDict, SecretStr

class IniciarSesionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    usuario_registro:int
    password:SecretStr
    tipo_sesion:str="cliente"