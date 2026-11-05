from app.domain.entities.catalogo.producto import Producto
from abc import ABC, abstractmethod 

class ProductoRepository(ABC):
    @abstractmethod
    def crear(self, producto: Producto) -> Producto:
       pass #no hacer nada, solo se define la firma del metodo, la implementacion se hace en la clase que hereda de esta.

    @abstractmethod
    def obtener_todos(self) -> list[Producto]:
        pass

    @abstractmethod
    def obtener_por_id(self, id: int) -> Producto | None:
         pass
        
    @abstractmethod
    def obtener_para_actualizar(self, id: int) -> Producto | None:
        """Lee existencias actuales y mantiene exclusión hasta terminar la actualización."""

    @abstractmethod
    def actualizar(self, producto: Producto, id: int) -> Producto:
       pass

    @abstractmethod
    def eliminar(self, id: int) -> None:
       pass

    @abstractmethod
    def actualizar_imagen(self, id: int, referencia: str) -> tuple[Producto, str | None]:
        """Sustituye solo la referencia y devuelve el producto y la referencia anterior."""

    @abstractmethod
    def actualizar_documento(self, id: int, referencia: str) -> tuple[Producto, str | None]:
        """Sustituye solo el PDF y devuelve el producto y la referencia anterior."""
