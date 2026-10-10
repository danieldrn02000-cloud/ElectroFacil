from pydantic import BaseModel, ConfigDict

class CategoriaRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    nombre: str