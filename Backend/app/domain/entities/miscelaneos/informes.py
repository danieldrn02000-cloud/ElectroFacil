from datetime import datetime, date, timezone
from decimal import Decimal
from uuid import UUID, uuid4

class Informe:
    def __init__(
        self,
        tipo: str,
        archivo: str,
        fecha_inicio: date,
        fecha_final: date,
        fecha_creacion: datetime = None,
        id: int | None = None,
    ) -> None:
        self.tipo = tipo
        self.archivo = archivo
        self.fecha_inicio = fecha_inicio
        self.fecha_final = fecha_final
        self.fecha_creacion = fecha_creacion
        self.id = id
