from abc import ABC, abstractmethod
from datetime import datetime

from app.domain.entities.miscelaneos.sugerencias import Sugerencia


# Solo alta y consulta: el módulo no ofrece modificaciones ni eliminaciones.
class SugerenciaRepository(ABC):
    @abstractmethod
    def crear(self, sugerencia: Sugerencia) -> Sugerencia:
        pass

    @abstractmethod
    def obtener_todos(self, limite: int, desplazamiento: int,
                      desde: datetime | None = None,
                      hasta: datetime | None = None) -> list[Sugerencia]:
        pass
