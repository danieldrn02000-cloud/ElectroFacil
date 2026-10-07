from pydantic import BaseModel
from datetime import datetime
from decimal import Decimal

class ReembolsoAceptarRequest(BaseModel):
    revisado_por_id: int
    observacion_revision: str | None = None
