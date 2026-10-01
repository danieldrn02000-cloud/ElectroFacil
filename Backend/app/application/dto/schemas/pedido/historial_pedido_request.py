from pydantic import BaseModel
from decimal import Decimal

class HistorialPedidoRequest(BaseModel):
    orden_pedido_id: int
    tipo_evento: str
    clave_evento: str
    usuario_id: int
