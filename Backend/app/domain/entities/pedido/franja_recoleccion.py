
from datetime import datetime
class FranjaRecoleccion:

    def __init__(
        self,
        cupo: int ,
        inicio: datetime | None = None,
        activo: bool = True,
        id: int | None = None,
    ) -> None:
        self.inicio = inicio
        self.cupo = cupo
        self.activo = activo
        self.id = id
