from pydantic import BaseModel
from decimal import Decimal

class ProductoRequestUpdate(BaseModel):
    nombre: str
    descripcion: str
    precio: Decimal
    categoria_id: int
    stock_fisico: int
    stock_referencia: int
    stock_reservado: int
    imagen_url: str
    doc_tecnico: str
    porcentaje_escasez: Decimal