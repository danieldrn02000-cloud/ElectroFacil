from app.domain.entities.usuario.sesiones_usuarios import SesionUsuario as Entidad
from abc import ABC, abstractmethod

class SesionUsuarioRepository(ABC):
    @abstractmethod
    def crear(self, entidad: Entidad) -> Entidad:
        pass

    @abstractmethod
    def obtener_por_id(self, id: int) -> Entidad | None:
        pass

    @abstractmethod
    def obtener_todos(self, limite: int = 100, desplazamiento: int = 0, filtros: dict | None = None) -> list[Entidad]:
        pass

    @abstractmethod
    def actualizar(self, entidad: Entidad, id: int) -> Entidad | None:
        pass

