from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator


# Entradas cerradas: precio, total, propietario y estado se obtienen del servidor.
class AgregarCarritoRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    producto_id: int = Field(gt=0, strict=True)
    cantidad: int = Field(default=1, gt=0, le=2147483647, strict=True)


class CambiarCantidadRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    delta: Literal[-1, 1]

    @field_validator('delta', mode='before')
    @classmethod
    def entero_estricto(cls, valor):
        if type(valor) is not int:
            raise ValueError('La cantidad debe ser un entero.')
        return valor


class VentaMostradorRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    carrito_id: int = Field(gt=0, strict=True)
    revision: str = Field(pattern=r'^[a-f0-9]{64}$')
    metodo: Literal['efectivo', 'tarjeta']
