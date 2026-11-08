from decimal import Decimal
from app.domain.policies.disponibilidad_producto import estado_disponibilidad

class Producto:
    def __init__(
            self, 
            id: None, 
            nombre: str,
            descripcion:str,
            precio: Decimal,
            stock_fisico: int,
            stock_referencia: int,
            stock_reservado : Decimal,
            stock_disponible : int,
            imagen_url: str,
            doc_tecnico_url: str,
            activo: bool,
            categoria_id : int,
            porcentaje_escasez: Decimal,
            valor: str | None = None,
            estado: str | None = None,
            ):
        self.id = id
        self.nombre = nombre
        self.valor = valor
        self.descripcion = descripcion
        self.precio = precio
        self.stock_fisico = stock_fisico   
        self.stock_referencia = stock_referencia
        self.porcentaje_escasez = porcentaje_escasez
        self.imagen_url = imagen_url
        self.doc_tecnico_url = doc_tecnico_url
        self.activo = activo
        self.categoria_id = categoria_id
        self.stock_reservado = stock_reservado
        self.stock_disponible = stock_disponible
        self.estado = estado or estado_disponibilidad(stock_disponible, stock_referencia)


