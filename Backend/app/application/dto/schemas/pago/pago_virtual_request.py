from datetime import datetime, date, timezone
from decimal import Decimal
from uuid import UUID, uuid4
from pydantic import BaseModel

class PagoVirtualRequest(BaseModel):
    pedido_id: int
    importe: Decimal
    external_reference: str
    moneda: str = 'MXN'
