from datetime import datetime, date, timezone
from decimal import Decimal
from uuid import UUID, uuid4
from pydantic import BaseModel

class InformeRequest(BaseModel):
    tipo: str
    archivo: str
    fecha_inicio: date
    fecha_final: date
