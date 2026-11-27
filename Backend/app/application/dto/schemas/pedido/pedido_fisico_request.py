from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field, SecretStr
from typing import Literal

class PedidoFisicoRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    carrito_id: int = Field(gt=0,strict=True)
    revision: str = Field(pattern=r'^[a-f0-9]{64}$')
    fecha_programada: datetime

class CheckoutCarritoRequest(PedidoFisicoRequest):
    total: Decimal = Field(gt=0, max_digits=12, decimal_places=2)

class EntregarPedidoRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    metodo: Literal['efectivo','tarjeta','mercadopago']
    identificacion: Literal['qr', 'codigo', 'password']
    credencial: SecretStr = Field(min_length=1, max_length=128)
