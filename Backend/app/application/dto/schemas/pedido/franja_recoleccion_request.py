from datetime import date, time
from pydantic import BaseModel, ConfigDict

class FranjaRecoleccionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    fecha_inicio: date
    hora_inicio: time
