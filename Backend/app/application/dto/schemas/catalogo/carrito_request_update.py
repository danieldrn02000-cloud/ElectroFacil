from pydantic import BaseModel, ConfigDict

class CarritoRequestUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    estado: bool | None = None
