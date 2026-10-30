from io import BytesIO
from pathlib import Path
import re
from uuid import uuid4

from pypdf import PdfReader
from pypdf.errors import PyPdfError

from app.domain.ports.catalogo.almacen_documentos import AlmacenDocumentos
from app.infrastructure.archivos import MAX_BYTES_DOCUMENTO, RUTA_DOCUMENTOS


# Validación del contenido: la extensión y el MIME recibidos no prueban que sea PDF.
class DocumentosLocales(AlmacenDocumentos):
    def __init__(self, carpeta: Path):
        self.carpeta = carpeta
        self.carpeta.mkdir(parents=True, exist_ok=True)

    def guardar(self, contenido: bytes) -> str:
        if not contenido or len(contenido) > MAX_BYTES_DOCUMENTO:
            raise ValueError("Selecciona un PDF de hasta 10 MB.")
        if not contenido.startswith(b"%PDF-"):
            raise ValueError("El archivo no contiene un PDF válido.")
        try:
            lector = PdfReader(BytesIO(contenido), strict=True)
            if lector.is_encrypted:
                raise ValueError("El PDF no debe estar protegido con contraseña.")
            if not 1 <= len(lector.pages) <= 500:
                raise ValueError("El PDF debe tener entre 1 y 500 páginas.")
            for pagina in lector.pages:
                # Comprobar que las páginas y sus dimensiones se pueden leer.
                if pagina.mediabox.width <= 0 or pagina.mediabox.height <= 0:
                    raise ValueError("El PDF contiene una página inválida.")
        except (PyPdfError, OSError, TypeError, KeyError, IndexError, RecursionError) as error:
            raise ValueError("El PDF está dañado o no se puede leer.") from error

        # Una URL nueva por sustitución; nunca usar el nombre original como ruta.
        nombre = f"{uuid4().hex}.pdf"
        ruta = self.carpeta / nombre
        try:
            with ruta.open("xb") as archivo:
                archivo.write(contenido)
        except OSError:
            ruta.unlink(missing_ok=True)
            raise
        return f"{RUTA_DOCUMENTOS}/{nombre}"

    def eliminar(self, referencia: str | None) -> None:
        if referencia and re.fullmatch(r"/media/documentos/[0-9a-f]{32}\.pdf", referencia):
            (self.carpeta / referencia.rsplit("/", 1)[1]).unlink(missing_ok=True)
