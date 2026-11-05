from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field
from typing import Literal

class PedidoFisicoRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    carrito_id: int = Field(gt=0,strict=True)
    revision: str = Field(pattern=r'^[a-f0-9]{64}$')
    fecha_programada: datetime

class EntregarPedidoRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    metodo: Literal['efectivo','tarjeta']
