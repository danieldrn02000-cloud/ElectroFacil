from app.domain.entities.pedido.franja_recoleccion import FranjaRecoleccion as Entidad
from app.domain.ports.pedido.franja_recoleccion_repository import FranjaRecoleccionRepository as Repository
from datetime import datetime, date, time
from zoneinfo import ZoneInfo

class Crear:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(
        self,
        fecha_inicio: date,
        hora_inicio: time,
        cupo: int = 1
    ) -> Entidad:
        datos = {
            "fecha_inicio": fecha_inicio,
            "hora_inicio": hora_inicio,
            "cupo": cupo
        }
        datos["inicio"] = datetime.combine(datos.pop("fecha_inicio"), datos.pop("hora_inicio"), tzinfo=ZoneInfo("America/Mexico_City"))
        inicio = datos['inicio']
        if inicio.tzinfo is None:
            inicio = inicio.replace(tzinfo=ZoneInfo('America/Mexico_City'))
        inicio = inicio.astimezone(ZoneInfo('America/Mexico_City'))
        if inicio.second or inicio.microsecond or inicio.minute % 10:
            raise ValueError('La franja debe iniciar cada diez minutos, sin segundos')
        if inicio.weekday() >= 5 or not 8 <= inicio.hour < 17:
            raise ValueError('Horario de lunes a viernes, de 08:00 a 16:50')
        if not 0 <= datos['cupo'] <= 5:
            raise ValueError('El cupo ocupado debe estar entre cero y cinco')
        datos['inicio'] = inicio
        entidad = Entidad(**datos)
        return self.repositorio.crear(entidad)
