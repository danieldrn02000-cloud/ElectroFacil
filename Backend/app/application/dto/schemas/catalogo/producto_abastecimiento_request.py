from pydantic import BaseModel, ConfigDict, Field

class ProductoAbastecimientoRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    cantidad: int = Field(gt=0)
    motivo: str
    clave_operacion: str
    responsable_registro: int | None = None
