from io import BytesIO
from pathlib import Path
import re
import warnings
from uuid import uuid4

from PIL import Image, ImageOps, UnidentifiedImageError

from app.domain.ports.catalogo.almacen_imagenes import AlmacenImagenes
from app.infrastructure.archivos import MAX_BYTES_IMAGEN, RUTA_IMAGENES


# Validación por contenido y normalización: nunca confiar en nombre ni Content-Type.
class ImagenesLocales(AlmacenImagenes):
    def __init__(self, carpeta: Path):
        self.carpeta = carpeta
        self.carpeta.mkdir(parents=True, exist_ok=True)

    def guardar(self, contenido: bytes) -> str:
        if not contenido or len(contenido) > MAX_BYTES_IMAGEN:
            raise ValueError("Selecciona una imagen de hasta 5 MB.")
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("error", Image.DecompressionBombWarning)
                with Image.open(BytesIO(contenido)) as original:
                    if original.format not in {"JPEG", "PNG", "WEBP"}:
                        raise ValueError("Solo se admiten imágenes JPEG, PNG o WebP.")
                    if original.width * original.height > 20_000_000:
                        raise ValueError("La imagen no puede superar 20 millones de píxeles.")
                    if getattr(original, "is_animated", False):
                        raise ValueError("Selecciona una imagen sin animación.")
                    original.verify()
                with Image.open(BytesIO(contenido)) as original:
                    original.load()
                    imagen = ImageOps.exif_transpose(original).convert("RGBA")
                    imagen.thumbnail((2400, 2400))
                    salida = BytesIO()
                    # Nueva imagen sin EXIF ni metadatos del archivo recibido.
                    imagen.save(salida, format="WEBP", quality=85)
        except (UnidentifiedImageError, OSError, SyntaxError,
                Image.DecompressionBombError, Image.DecompressionBombWarning) as error:
            raise ValueError("El archivo no contiene una imagen válida o está dañado.") from error

        # UUID impide colisiones y cambia la URL al sustituir la imagen (sin caché antigua).
        nombre = f"{uuid4().hex}.webp"
        ruta = self.carpeta / nombre
        try:
            with ruta.open("xb") as archivo:
                archivo.write(salida.getvalue())
        except OSError:
            ruta.unlink(missing_ok=True)
            raise
        return f"{RUTA_IMAGENES}/{nombre}"

    def eliminar(self, referencia: str | None) -> None:
        # No borrar URLs externas, rutas arbitrarias ni archivos ajenos al almacén.
        if referencia and re.fullmatch(r"/media/productos/[0-9a-f]{32}\.webp", referencia):
            (self.carpeta / referencia.rsplit("/", 1)[1]).unlink(missing_ok=True)
