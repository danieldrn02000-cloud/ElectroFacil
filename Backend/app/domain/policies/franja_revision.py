from datetime import timedelta
from app.domain.policies.horarios_recoleccion import ZONA

# Siguiente límite de diez minutos para las revisiones periódicas.
def proxima_revision(ahora):
    if ahora.tzinfo is None: raise ValueError('El reloj debe incluir zona horaria.')
    
    local = ahora.astimezone(ZONA)
    return local.replace(minute=local.minute // 10 * 10, second=0, microsecond=0) + timedelta(minutes=10)

# Recuperación inicial con el reloj lógico de la última franja, sin adelantar sus vencimientos.
def ultima_revision(ahora):
    if ahora.tzinfo is None: raise ValueError('El reloj debe incluir zona horaria.')
    local = ahora.astimezone(ZONA)
    return local.replace(minute=local.minute // 10 * 10, second=0, microsecond=0)
