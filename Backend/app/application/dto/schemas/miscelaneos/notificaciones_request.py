from datetime import datetime, date, timezone
from decimal import Decimal
from uuid import UUID, uuid4
from pydantic import BaseModel

class NotificacionRequest(BaseModel):
    usuario_registro: int
    tipo: str
    destinatario: str
    clave_evento: str