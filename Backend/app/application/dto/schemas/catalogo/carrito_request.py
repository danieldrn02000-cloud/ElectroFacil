from pydantic import BaseModel

class Request(BaseModel):
    registro_usuario: int