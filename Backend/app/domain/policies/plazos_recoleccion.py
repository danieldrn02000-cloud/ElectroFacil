from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

ZONA = ZoneInfo('America/Mexico_City')
INICIO_DEMOSTRACION = datetime(2026, 11, 27, 18, tzinfo=ZONA)
FIN_DEMOSTRACION = datetime(2026, 11, 30, tzinfo=ZONA)


def siguiente_dia_habil(fecha):
    # Calcular en la zona de la tienda: un viernes por la tarde puede ser sábado en UTC.
    fecha = fecha.astimezone(ZONA) + timedelta(days=1)
    while fecha.weekday() >= 5:
        fecha += timedelta(days=1)
    return fecha


def limites_recoleccion(fecha):
    retiro = siguiente_dia_habil(fecha)
    return retiro, siguiente_dia_habil(retiro)


def limites_pedido_listo(listo_en, programada=None):
    # Durante la demostración los plazos se cuentan desde la preparación, en horas corridas.
    if INICIO_DEMOSTRACION <= listo_en < FIN_DEMOSTRACION:
        inicio = listo_en.astimezone(timezone.utc)
        return inicio + timedelta(hours=24), inicio + timedelta(hours=48)
    return limites_recoleccion(max(listo_en, programada) if programada else listo_en)
