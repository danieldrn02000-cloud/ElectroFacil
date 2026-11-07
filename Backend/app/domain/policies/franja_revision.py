from datetime import timedelta
from app.domain.policies.horarios_recoleccion import ZONA

# Siempre el siguiente límite de diez minutos, también al arrancar o recuperar el proceso.
def proxima_revision(ahora):
    if ahora.tzinfo is None: raise ValueError('El reloj debe incluir zona horaria.')
    
    local = ahora.astimezone(ZONA)
    return local.replace(minute=local.minute // 10 * 10, second=0, microsecond=0) + timedelta(minutes=10)
