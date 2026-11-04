from app.domain.entities.usuario.usuario import Usuario
from abc import ABC, abstractmethod 

class UsuarioRepository(ABC):
    @abstractmethod
    def crear(self, usuario: Usuario) -> Usuario:
       pass #no hacer nada, solo se define la firma del metodo, la implementacion se hace en la clase que hereda de esta.

    @abstractmethod
    def obtener_todos(self) -> list[Usuario]:
        pass

    @abstractmethod
    def obtener_por_registro(self, id: int) -> Usuario | None:
       pass

    @abstractmethod
    def actualizar(self, usuario: Usuario, id: int) -> Usuario:
       pass

    @abstractmethod
    def eliminar(self, id: int) -> None:
       pass

    @abstractmethod
    def habilitar_suspension_vencida(self, registro: int, hoy) -> Usuario | None:
       pass
