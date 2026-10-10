from decimal import Decimal
from pydantic import BaseModel, ConfigDict

class OrdenPedidoRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    registro_usuario: int
    franja_id: int
    metodo_pago: str
    total: Decimal
    clave_idempotencia: str
    estado_pago: str = "pendiente"
