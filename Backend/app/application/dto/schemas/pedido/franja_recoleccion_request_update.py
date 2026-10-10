from datetime import date, time
from pydantic import BaseModel, ConfigDict

class FranjaRecoleccionRequestUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    cupo: int | None = None
