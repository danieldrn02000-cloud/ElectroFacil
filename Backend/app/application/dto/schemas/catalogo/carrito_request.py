from pydantic import BaseModel, ConfigDict

class CarritoRequest(BaseModel):
    model_config = ConfigDict(extra = "forbid")
    registro_usuario: int