import re
from xml.etree import ElementTree as ET
from app.infrastructure.archivos import MAX_BYTES_ICONO

#se valida y se prepara un archivo SVG antes de enviarlo a cloudinary
def normalizar_icono(contenido: bytes) -> bytes:
    #validación de tamaño
    if not contenido or len(contenido) > MAX_BYTES_ICONO:
        raise ValueError("Selecciona un SVG de hasta 128 KB.")
    
    try:
        #decodificación y analisis XML
        texto = contenido.decode("utf-8-sig")
        if re.search(r"<!\s*(DOCTYPE|ENTITY)", texto, re.I):
            raise ValueError("El SVG no puede contener entidades ni declaraciones externas.")
        raiz = ET.fromstring(texto)
    except (UnicodeError, ET.ParseError) as error:
        raise ValueError("El archivo no contiene un SVG válido en UTF-8.") from error

    #se comprueba que el archivo sea realmente svg y use el espacio de nombre estandar
    espacio = "{http://www.w3.org/2000/svg}"
    if raiz.tag != espacio + "svg":
        raise ValueError("Selecciona un SVG con su espacio de nombres estándar.")

    #etiquetas permitidas
    etiquetas = {"svg", "g", "path", "circle", "rect", "line", "polyline", "polygon", "ellipse", "title", "desc"}
    atributos = {"viewBox", "width", "height", "fill", "stroke", "stroke-width", "stroke-linecap", "stroke-linejoin", "stroke-dasharray", "stroke-dashoffset", "stroke-opacity", "fill-opacity", "fill-rule", "clip-rule", "opacity", "d", "points", "cx", "cy", "r", "rx", "ry", "x", "y", "x1", "x2", "y1", "y2", "transform", "vector-effect", "preserveAspectRatio", "class", "id"}
    elementos = list(raiz.iter())
    if len(elementos) > 1000:
        raise ValueError("El SVG contiene demasiados elementos.")

    #atributos permitidos
    for elemento in elementos:
        if elemento.tag.removeprefix(espacio) not in etiquetas:
            raise ValueError("El SVG debe contener solo formas estáticas, sin scripts ni recursos externos.")
        
        for atributo, valor in elemento.attrib.items():
            if atributo not in atributos or re.search(r"url\s*\(|javascript:|https?:|data:", valor, re.I):
                raise ValueError("El SVG contiene atributos o referencias no admitidos.")
    ET.register_namespace("", "http://www.w3.org/2000/svg")
    return ET.tostring(raiz, encoding="utf-8")
