from pydantic import BaseModel, ConfigDict, Field, SecretStr


# Entrada pública cerrada: el cliente no puede elegir rol, estado ni fechas.
class SolicitudRegistro(BaseModel):
    model_config = ConfigDict(extra="forbid")
    registro: int
    nombre: str = Field(min_length=1, max_length=100)
    apellidos: str = Field(min_length=1, max_length=100)
    correo: str = Field(min_length=1, max_length=254)
    password_hash: SecretStr = Field(min_length=8, max_length=128)


# El servidor acepta seis dígitos; el separador visual solo existe en React.
class ConfirmacionRegistro(BaseModel):
    model_config = ConfigDict(extra="forbid")
    codigo: str = Field(pattern=r"^[0-9]{6}$")
