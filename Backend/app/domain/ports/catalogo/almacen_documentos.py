from abc import ABC, abstractmethod


# Contrato de almacenamiento independiente de HTTP, carpetas y librerías PDF.
class AlmacenDocumentos(ABC):
    @abstractmethod
    def guardar(self, contenido: bytes) -> str:
        """Valida un PDF, lo guarda y devuelve su referencia pública."""

    @abstractmethod
    def eliminar(self, referencia: str | None) -> None:
        """Elimina únicamente documentos administrados por este almacén."""
