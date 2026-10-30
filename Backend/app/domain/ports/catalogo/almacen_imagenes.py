from abc import ABC, abstractmethod


# Puerto de almacenamiento: la aplicación no conoce carpetas, Pillow ni FastAPI.
class AlmacenImagenes(ABC):
    @abstractmethod
    def guardar(self, contenido: bytes) -> str:
        """Valida la imagen, la almacena y devuelve su referencia pública."""

    @abstractmethod
    def eliminar(self, referencia: str | None) -> None:
        """Elimina únicamente archivos administrados por este almacén."""
