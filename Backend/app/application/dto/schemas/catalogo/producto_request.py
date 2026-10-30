from decimal import Decimal
from pydantic import BaseModel, ConfigDict

class ProductoRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    nombre: str
    precio: Decimal
    categoria_id: int
    stock_fisico: int
    descripcion: str | None = None
    # La referencia de imagen la genera el endpoint protegido de archivos.
    valor: str | None = None
    porcentaje_escasez: Decimal = Decimal("15")
