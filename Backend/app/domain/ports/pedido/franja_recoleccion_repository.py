from app.domain.entities.pedido.franja_recoleccion import FranjaRecoleccion as Entidad
from abc import ABC, abstractmethod 

class FranjaRecoleccionRepository(ABC):
    @abstractmethod
    def crear(self, entidad: Entidad) -> Entidad:
       pass #no hacer nada, solo se define la firma del metodo, la implementacion se hace en la clase que hereda de esta.

    @abstractmethod
    def obtener_todos(self) -> list[Entidad]:
        pass
    
    @abstractmethod
    def obtener_por_id(self, id: int) -> Entidad | None:
         pass
        
    @abstractmethod
    def actualizar(self, carrito: Entidad, id: int) -> Entidad:
       pass

    @abstractmethod
    def eliminar(self, id: int) -> None:
       pass

    @abstractmethod
    def obtener_por_inicio_bloqueado(self, inicio) -> Entidad | None:
        """Serializa reservas para una ocurrencia, incluso si la fila aún no existe."""
