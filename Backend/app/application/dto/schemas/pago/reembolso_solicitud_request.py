from datetime import datetime, date, timezone
from decimal import Decimal
from uuid import UUID, uuid4
from pydantic import BaseModel

class ReembolsoRequest(BaseModel):
    pago_id: int
    importe: Decimal
    motivo: str
