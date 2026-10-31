from pathlib import Path
import re
from uuid import uuid4
from xml.etree import ElementTree as ET

from app.domain.ports.catalogo.almacen_iconos import AlmacenIconos
from app.infrastructure.archivos import MAX_BYTES_ICONO, RUTA_ICONOS


# SVG estáticos de geometría: sin código, CSS, entidades ni recursos externos.
class IconosLocales(AlmacenIconos):
    def __init__(self, carpeta: Path):
        self.carpeta = carpeta
        carpeta.mkdir(parents=True, exist_ok=True)

    def guardar(self, contenido: bytes) -> str:
        if not contenido or len(contenido) > MAX_BYTES_ICONO:
            raise ValueError("Selecciona un SVG de hasta 128 KB.")
        try:
            texto = contenido.decode("utf-8-sig")
            if re.search(r"<!\s*(DOCTYPE|ENTITY)", texto, re.I):
                raise ValueError("El SVG no puede contener entidades ni declaraciones externas.")
            raiz = ET.fromstring(texto)
        except (UnicodeError, ET.ParseError) as error:
            raise ValueError("El archivo no contiene un SVG válido en UTF-8.") from error
        espacio = "{http://www.w3.org/2000/svg}"
        if raiz.tag != espacio + "svg":
            raise ValueError("Selecciona un SVG con su espacio de nombres estándar.")
        etiquetas = {"svg", "g", "path", "circle", "rect", "line", "polyline", "polygon", "ellipse", "title", "desc"}
        atributos = {"viewBox", "width", "height", "fill", "stroke", "stroke-width", "stroke-linecap", "stroke-linejoin", "stroke-dasharray", "stroke-dashoffset", "stroke-opacity", "fill-opacity", "fill-rule", "clip-rule", "opacity", "d", "points", "cx", "cy", "r", "rx", "ry", "x", "y", "x1", "x2", "y1", "y2", "transform", "vector-effect", "preserveAspectRatio", "class", "id"}
        elementos = list(raiz.iter())
        if len(elementos) > 1000:
            raise ValueError("El SVG contiene demasiados elementos.")
        for elemento in elementos:
            if elemento.tag.removeprefix(espacio) not in etiquetas:
                raise ValueError("El SVG debe contener solo formas estáticas, sin scripts ni recursos externos.")
            for atributo, valor in elemento.attrib.items():
                if atributo not in atributos or re.search(r"url\s*\(|javascript:|https?:|data:", valor, re.I):
                    raise ValueError("El SVG contiene atributos o referencias no admitidos.")
        ET.register_namespace("", "http://www.w3.org/2000/svg")
        nombre = f"{uuid4().hex}.svg"
        ruta = self.carpeta / nombre
        try:
            with ruta.open("xb") as archivo:
                archivo.write(ET.tostring(raiz, encoding="utf-8"))
        except OSError:
            ruta.unlink(missing_ok=True)
            raise
        return f"{RUTA_ICONOS}/{nombre}"

    def eliminar(self, referencia: str | None) -> None:
        if referencia and re.fullmatch(r"/media/iconos/[0-9a-f]{32}\.svg", referencia):
            (self.carpeta / referencia.rsplit("/", 1)[1]).unlink(missing_ok=True)
