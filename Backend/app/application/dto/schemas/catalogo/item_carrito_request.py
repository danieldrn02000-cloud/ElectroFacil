from pydantic import BaseModel, ConfigDict

class ItemCarritoRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    carrito_id: int
    producto_id: int
    cantidad: int
