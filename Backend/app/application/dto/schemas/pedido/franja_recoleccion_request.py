from pydantic import BaseModel
from zoneinfo import ZoneInfo
from datetime import date, time, datetime
class FranjaRecoleccionRequest(BaseModel):
    fecha_inicio: date
    hora_inicio: time
    
def unir_fecha(datos: FranjaRecoleccionRequest) -> datetime:
        if datos.hora_inicio.second != 0 or datos.hora_inicio.microsecond != 0:
            raise ValueError("la hora no debe incluir segundos")

        return datetime.combine(
            datos.fecha_inicio,
            datos.hora_inicio,
            tzinfo=ZoneInfo("America/Mexico_City")
        )