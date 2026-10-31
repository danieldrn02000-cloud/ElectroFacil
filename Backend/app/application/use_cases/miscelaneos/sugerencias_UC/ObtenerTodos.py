from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from app.domain.ports.miscelaneos.sugerencias_repository import SugerenciaRepository
from app.domain.policies.permisos_sugerencias import autorizar_lectura_sugerencias


# Filtrar un día local como intervalo UTC, antes de paginar en el repositorio.
class ObtenerTodos:
    def __init__(self, repositorio: SugerenciaRepository):
        self.repositorio = repositorio

    def ejecutar(self, limite: int = 20, desplazamiento: int = 0,
                 fecha: date | None = None, zona_horaria: str = "America/Mexico_City",
                 *, rol_responsable: str):
        autorizar_lectura_sugerencias(rol_responsable)
        if not 1 <= limite <= 100 or desplazamiento < 0:
            raise ValueError("Paginación inválida.")
        desde = hasta = None
        if fecha is not None:
            try:
                zona = ZoneInfo(zona_horaria)
                desde = datetime.combine(fecha, time.min, zona).astimezone(timezone.utc)
                hasta = datetime.combine(fecha + timedelta(days=1), time.min, zona).astimezone(timezone.utc)
            except (ZoneInfoNotFoundError, ValueError, OverflowError) as error:
                raise ValueError("Fecha o zona horaria inválida.") from error
        return self.repositorio.obtener_todos(limite, desplazamiento, desde, hasta)
