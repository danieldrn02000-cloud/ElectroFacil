from pydantic import BaseModel

class Request(BaseModel):
    carrito_id: int
    producto_id: int
    cantidad: int