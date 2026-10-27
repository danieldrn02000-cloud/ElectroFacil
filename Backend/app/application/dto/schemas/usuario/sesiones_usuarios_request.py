from datetime import datetime, date, timezone
from decimal import Decimal
from uuid import UUID, uuid4
from pydantic import BaseModel
from typing import Literal

class SesionUsuarioRequest(BaseModel):
    usuario_registro: int
    token_hash: str
    expira_en: datetime
    tipo_sesion: Literal["cliente", "personal"]
