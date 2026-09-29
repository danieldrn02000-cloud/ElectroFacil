from app.domain.entities.catalogo.categoria import Categoria
from abc import ABC, abstractmethod 

class CategoriaRepository(ABC):
    @abstractmethod
    def crear(self, categoria: Categoria) -> Categoria:
       pass #no hacer nada, solo se define la firma del metodo, la implementacion se hace en la clase que hereda de esta.

    @abstractmethod
    def obtener_todos(self) -> list[Categoria]:
        pass
    
    @abstractmethod
    def obtener_por_id(self, id: int) -> Categoria | None:
         pass
        
    @abstractmethod
    def actualizar(self, categoria: Categoria, id: int) -> Categoria:
       pass

    @abstractmethod
    def eliminar(self, id: int) -> None:
       pass