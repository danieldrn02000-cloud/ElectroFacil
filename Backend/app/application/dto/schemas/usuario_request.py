from pydantic import BaseModel

class UsuarioRequest(BaseModel):
    registro: int
    nombre: str
    apellidos: str
    correo: str
    password_hash: str
    rol: str
    
