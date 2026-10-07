from pydantic import BaseModel
from datetime import datetime
from decimal import Decimal

class PagoVirtualAsignarPreferenciaRequest(BaseModel):
    mercadopago_preference_id: str
