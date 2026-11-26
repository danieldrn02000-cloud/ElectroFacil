from io import BytesIO

from pypdf import PdfReader
from pypdf.errors import PyPdfError

from app.infrastructure.archivos import MAX_BYTES_DOCUMENTO


def validar_pdf(contenido: bytes) -> bytes:
    """Comprueba el contenido y devuelve el PDF para subirlo sin rasterizarlo."""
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
            if pagina.mediabox.width <= 0 or pagina.mediabox.height <= 0:
                raise ValueError("El PDF contiene una página inválida.")
    except (PyPdfError, OSError, TypeError, KeyError, IndexError, RecursionError) as error:
        raise ValueError("El PDF está dañado o no se puede leer.") from error

    return contenido
