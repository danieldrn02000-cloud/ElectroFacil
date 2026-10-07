from app.domain.entities.catalogo.movimiento_inventario import MovimientoInventario as Entidad
from abc import ABC, abstractmethod

class MovimientoInventarioRepository(ABC):
    @abstractmethod
    def crear(self, entidad: Entidad) -> Entidad:
        pass

    @abstractmethod
    def obtener_por_id(self, id: int) -> Entidad | None:
        pass

    @abstractmethod
    def obtener_todos(self, limite: int = 100, desplazamiento: int = 0, filtros: dict | None = None) -> list[Entidad]:
        pass

