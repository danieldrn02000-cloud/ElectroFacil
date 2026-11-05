from datetime import datetime, timedelta, timezone
from app.domain.policies.horarios_recoleccion import ZONA

# Reglas de agenda reutilizadas tanto al mostrar opciones como al confirmar con bloqueo.
def validar_fecha(fecha, ahora=None):
    if fecha.tzinfo is None:
        raise ValueError('La fecha programada debe incluir su zona horaria.')
    fecha = fecha.astimezone(ZONA)
    ahora = (ahora or datetime.now(timezone.utc)).astimezone(ZONA)
    if fecha.second or fecha.microsecond or fecha.minute % 10 or fecha.weekday() >= 5 or not 8 <= fecha.hour < 17:
        raise ValueError('Selecciona una franja de diez minutos de lunes a viernes entre 08:00 y 16:50.')
    if fecha <= ahora + timedelta(minutes=10) or fecha.date() > ahora.date() + timedelta(days=14):
        raise ValueError('La franja debe tener más de diez minutos de anticipación y estar dentro de dos semanas.')
    return fecha
