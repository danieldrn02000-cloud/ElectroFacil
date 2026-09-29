from pydantic import BaseModel
from decimal import Decimal
class ProductoRequest(BaseModel):
    nombre: str
    descripcion: str
    precio: Decimal
    categoria_id: int
    stock_fisico: int
    stock_referencia: int
    imagen_url: str
    doc_tecnico: str
    porcentaje_escasez: Decimal 