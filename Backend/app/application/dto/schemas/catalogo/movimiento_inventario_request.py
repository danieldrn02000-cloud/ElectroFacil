from datetime import datetime, date, timezone
from decimal import Decimal
from uuid import UUID, uuid4
from pydantic import BaseModel

class MovimientoInventarioRequest(BaseModel):
    producto_id: int
    tipo: str
    motivo: str
    clave_operacion: str
    delta_fisico: int = 0
    delta_reservado: int = 0
    responsable_registro: int | None = None
    pedido_id: int | None = None
