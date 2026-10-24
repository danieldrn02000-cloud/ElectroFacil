import re
import unicodedata
from datetime import datetime
from zoneinfo import ZoneInfo


# Regla de alta compartida por los adaptadores: no confiar solo en el navegador.
def validar_registro_cliente(registro: int, nombre: str, apellidos: str, correo: str) -> None:
    texto = str(registro)
    if not re.fullmatch(r"[0-9]{8}", texto):
        raise ValueError("El registro del cliente debe contener exactamente ocho dígitos")

    # El negocio pertenece a la comunidad escolar de México.
    anio_actual = datetime.now(ZoneInfo("America/Mexico_City")).year
    anio_ingreso = 2000 + int(texto[:2])
    if anio_ingreso < anio_actual - 6:
        raise ValueError(f"Solo se admiten registros desde {anio_actual - 6}")
    if anio_ingreso > anio_actual:
        raise ValueError("El año del registro no puede ser posterior al año actual")

    # Admitir nombres compuestos, acentos y ñ; rechazar números y signos.
    for etiqueta, valor in (("nombre", nombre), ("apellidos", apellidos)):
        normalizado = unicodedata.normalize("NFC", valor.strip())
        if not normalizado or not any(c.isalpha() for c in normalizado) or not all(c.isalpha() or c == " " for c in normalizado):
            raise ValueError(f"El campo {etiqueta} debe contener solamente letras y espacios")
    if not re.fullmatch(r"[^@\s]+@ceti\.mx", correo.strip(), re.IGNORECASE):
        raise ValueError("El correo institucional debe terminar en @ceti.mx")
    # El identificador debe aparecer en la parte del correo anterior al dominio.
    if texto not in correo.strip().split("@", 1)[0]:
        raise ValueError("El correo institucional debe incluir tu número de registro")
