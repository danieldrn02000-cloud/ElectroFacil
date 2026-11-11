from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, SecretStr
from typing import Literal

class PedidoFisicoRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    carrito_id: int = Field(gt=0,strict=True)
    revision: str = Field(pattern=r'^[a-f0-9]{64}$')
    fecha_programada: datetime

class EntregarPedidoRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    metodo: Literal['efectivo','tarjeta','mercadopago']
    identificacion: Literal['qr', 'codigo', 'password']
    credencial: SecretStr = Field(min_length=1, max_length=128)
