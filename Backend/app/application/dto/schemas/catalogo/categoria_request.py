from pydantic import BaseModel

class CategoriaRequest(BaseModel):
    nombre: str
