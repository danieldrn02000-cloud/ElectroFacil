from pydantic import BaseModel
from datetime import datetime
from decimal import Decimal

class NotificacionRegistrarResultadoIntentoRequest(BaseModel):
    enviado: bool
    error: str | None = None
