from pydantic import BaseModel, ConfigDict

class ItemCarritoRequestUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    cantidad: int | None = None
    activo: bool | None = None
