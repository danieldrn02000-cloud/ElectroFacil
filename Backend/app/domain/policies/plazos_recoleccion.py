from datetime import timedelta
from zoneinfo import ZoneInfo

ZONA = ZoneInfo('America/Mexico_City')


def siguiente_dia_habil(fecha):
    # Calcular en la zona de la tienda: un viernes por la tarde puede ser sábado en UTC.
    fecha = fecha.astimezone(ZONA) + timedelta(days=1)
    while fecha.weekday() >= 5:
        fecha += timedelta(days=1)
    return fecha


def limites_recoleccion(fecha):
    retiro = siguiente_dia_habil(fecha)
    return retiro, siguiente_dia_habil(retiro)
