from datetime import datetime, timezone
from zoneinfo import ZoneInfo


# La columna es DATE: los periodos se comparan con el calendario de la comunidad escolar.
def fecha_actual_mexico(ahora: datetime | None = None):
    return (ahora or datetime.now(timezone.utc)).astimezone(ZoneInfo("America/Mexico_City")).date()


def suspension_vencida(usuario, hoy):
    return usuario.estado == "suspendido" and usuario.suspendido_hasta is not None and hoy >= usuario.suspendido_hasta


class AccesoUsuarioDenegado(ValueError):
    pass
