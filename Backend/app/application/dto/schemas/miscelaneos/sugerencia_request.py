from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


# Entrada cerrada: ni usuario, ni fecha ni ID pueden enviarse desde el navegador.
class SugerenciaRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    opinion: str = Field(min_length=1, max_length=5000)


# Salida pública explícita para creación y lectura del historial.
class SugerenciaResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    opinion: str
    fecha: datetime
