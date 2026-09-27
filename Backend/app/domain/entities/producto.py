class Producto:
    def __init__(
            self, 
            id: None, 
            nombre: str,
            descripcion:str,
            precio: float,
            stock_fisico: float,
            stock_referencia: float,
            porcentaje_escasez: float,
            imagen_url: float,
            doc_tecnico_url: float,
            activo: bool,
            categoria_id : int
            ):
        self.id = id
        self.nombre = nombre
        self.descripcion = descripcion
        self.precio = precio
        self.stock_fisico = stock_fisico   
        self.stock_referencia = stock_referencia
        self.porcentaje_escasez = porcentaje_escasez
        self.imagen_url = imagen_url
        self.doc_tecnico_url = doc_tecnico_url
        self.activo = activo
        self.categoria_id = categoria_id


