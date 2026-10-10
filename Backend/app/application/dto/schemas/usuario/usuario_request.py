from pydantic import BaseModel, ConfigDict

class UsuarioRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    registro: int
    nombre: str
    apellidos: str
    correo: str
    password_hash: str
    rol: str = "cliente"
