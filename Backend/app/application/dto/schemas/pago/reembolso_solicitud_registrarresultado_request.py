from pydantic import BaseModel
from datetime import datetime
from decimal import Decimal

class ReembolsoRegistrarResultadoRequest(BaseModel):
    status_mp: str
    mercadopago_refund_id: str | None = None
    creado_en_mp: datetime | None = None
    observacion_revision: str | None = None
