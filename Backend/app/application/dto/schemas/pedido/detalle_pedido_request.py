from pydantic import BaseModel
from decimal import Decimal

class DetallePedidoRequest(BaseModel):
    orden_pedido_id : int
    producto_id: int
    cantidad: int
    precio_unitario: Decimal
    nombre_producto: str
    