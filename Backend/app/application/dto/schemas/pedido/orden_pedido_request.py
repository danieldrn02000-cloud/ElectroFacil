from pydantic import BaseModel
from decimal import Decimal

class OrdenPedidoRequest(BaseModel):
    registro_usuario: int
    franja_id : int
    metodo_pago : str
    total:Decimal
    clave_idempotencia: str
    estado_pago: str | None = "pendiente"
    