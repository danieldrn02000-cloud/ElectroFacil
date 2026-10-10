from pydantic import BaseModel, ConfigDict

class CategoriaRequestUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    nombre: str | None = None
    activa: bool | None = None
