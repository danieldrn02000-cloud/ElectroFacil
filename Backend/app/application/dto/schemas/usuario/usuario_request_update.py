from pydantic import BaseModel, ConfigDict

class UsuarioRequestUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    nombre: str | None = None
    apellidos: str | None = None
    correo: str | None = None
    password_hash: str | None = None
    rol: str | None = None
    estado: str | None = None
