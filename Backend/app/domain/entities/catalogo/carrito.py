from datetime import datetime

class Carrito:
    def __init__(
            self, 
            registro_usuario: int,
            estado: bool,
            creado_en: datetime|None = None,
            id: int | None = None
            ):
        self.id = id,
        self.estado = estado
        self.creado_en = creado_en
        self.registro_usuario = registro_usuario 
    


