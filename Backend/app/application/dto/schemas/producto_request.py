from pydantic import BaseModel

class ProductoRequest(BaseModel):
    nombre: str
    descripcion: str
    precio: float
    categoria_id: int
    stock_fisico: float
    stock_referencia: float
    imagen_url: str
    doc_tecnico: str