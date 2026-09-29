from app.domain.entities.catalogo.item_carrito import ItemCarrito
from abc import ABC, abstractmethod 

class ItemCarritoRepository(ABC):
    @abstractmethod
    def crear(self, item: ItemCarrito) -> ItemCarrito:
       pass #no hacer nada, solo se define la firma del metodo, la implementacion se hace en la clase que hereda de esta.

    @abstractmethod
    def obtener_todos(self) -> list[ItemCarrito]:
        pass
    
    @abstractmethod
    def obtener_por_id(self, id: int) -> ItemCarrito | None:
         pass
        
    @abstractmethod
    def actualizar(self, item: ItemCarrito, id: int) -> ItemCarrito:
       pass

    @abstractmethod
    def eliminar(self, id: int) -> None:
       pass