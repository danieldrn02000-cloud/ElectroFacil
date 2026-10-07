from pydantic import BaseModel

class UsuarioRequestUpdate(BaseModel):
    nombre: str
    apellidos: str
    password_hash: str
    rol: str
    correo: str
    
