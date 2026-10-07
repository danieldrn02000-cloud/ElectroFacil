from datetime import datetime, date, timezone
from decimal import Decimal
from uuid import UUID, uuid4
from pydantic import BaseModel

class EventoPagoRequest(BaseModel):
    pago_id: int
    accion: str
    status: str | None = None
    status_detail: str | None = None
