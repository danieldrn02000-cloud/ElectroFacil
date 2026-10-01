from app.domain.entities.pedido.historial_pedido import HistorialPedido as Entidad
from abc import ABC, abstractmethod 

class HistorialPedidoRepository(ABC):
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
    def eliminar(self, id: int) -> None:
       pass