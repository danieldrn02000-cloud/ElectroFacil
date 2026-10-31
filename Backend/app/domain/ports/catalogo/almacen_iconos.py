from abc import ABC, abstractmethod


# Contrato de almacenamiento independiente de HTTP, carpetas y librerías SVG.
class AlmacenIconos(ABC):
    @abstractmethod
    def guardar(self, contenido: bytes) -> str:
        """Valida un SVG, lo guarda y devuelve su referencia pública."""

    @abstractmethod
    def eliminar(self, referencia: str | None) -> None:
        """Elimina únicamente iconos administrados por este almacén."""
