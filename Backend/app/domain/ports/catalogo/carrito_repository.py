from app.domain.entities.catalogo.carrito import Carrito
from abc import ABC, abstractmethod 

class CarritoRepository(ABC):
    @abstractmethod
    def crear(self, carrito: Carrito) -> Carrito:
       pass #no hacer nada, solo se define la firma del metodo, la implementacion se hace en la clase que hereda de esta.

    @abstractmethod
    def obtener_todos(self) -> list[Carrito]:
        pass
    
    @abstractmethod
    def obtener_por_id(self, id: int) -> Carrito | None:
         pass
        
    @abstractmethod
    def actualizar(self, carrito: Carrito, id: int) -> Carrito:
       pass

    @abstractmethod
    def eliminar(self, id: int) -> None:
       pass