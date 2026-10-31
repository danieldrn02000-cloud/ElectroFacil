from datetime import datetime

class Sugerencia:
     def __init__(
            self,
            opinion: str,
            fecha: datetime,
            id: int | None = None,
        ) -> None:
            self.opinion = opinion
            self.fecha = fecha
            self.id = id