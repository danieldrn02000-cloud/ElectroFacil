from pathlib import Path
import re
from uuid import uuid4
from app.domain.ports.catalogo.almacen_iconos import AlmacenIconos
from app.infrastructure.archivos import RUTA_ICONOS
from app.adapters.outbound.archivos.validar_icono import normalizar_icono

# SVG estáticos de geometría: sin código, CSS, entidades ni recursos externos.
class IconosLocales(AlmacenIconos):
    def __init__(self, carpeta: Path):
        self.carpeta = carpeta
        carpeta.mkdir(parents=True, exist_ok=True)

    def guardar(self, contenido: bytes) -> str:
        seguro = normalizar_icono(contenido)
        nombre = f"{uuid4().hex}.svg"
        ruta = self.carpeta / nombre
        try:
            with ruta.open("xb") as archivo:
                archivo.write(seguro)
        except OSError:
            ruta.unlink(missing_ok=True)
            raise
        return f"{RUTA_ICONOS}/{nombre}"

    def eliminar(self, referencia: str | None) -> None:
        if referencia and re.fullmatch(r"/media/iconos/[0-9a-f]{32}\.svg", referencia):
            (self.carpeta / referencia.rsplit("/", 1)[1]).unlink(missing_ok=True)
