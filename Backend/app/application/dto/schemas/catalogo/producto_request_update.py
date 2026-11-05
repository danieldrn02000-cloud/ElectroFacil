from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field

class ProductoRequestUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    nombre: str | None = None
    precio: Decimal | None = None
    categoria_id: int | None = None
    stock_fisico: int | None = None
    stock_referencia: int | None = Field(default=None, ge=0, strict=True)
    descripcion: str | None = None
    # Cambiar la imagen requiere subir un archivo, no escribir una URL arbitraria.
    valor: str | None = None
    activo: bool | None = None
    stock_reservado: int | None = None
