from decimal import Decimal
from pydantic import BaseModel, ConfigDict

class ProductoRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    nombre: str
    precio: Decimal
    categoria_id: int
    stock_fisico: int
    descripcion: str | None = None
    imagen_url: str | None = None
    doc_tecnico_url: str | None = None
    porcentaje_escasez: Decimal = Decimal("15")
