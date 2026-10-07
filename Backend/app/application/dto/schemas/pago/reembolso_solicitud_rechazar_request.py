from pydantic import BaseModel
from datetime import datetime
from decimal import Decimal

class ReembolsoRechazarRequest(BaseModel):
    revisado_por_id: int
    observacion_revision: str
