from typing import Literal
from pydantic import BaseModel, ConfigDict

# El administrador elige solo el rol; la identidad y las sesiones vienen del servidor.
class CambioRolRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    rol: Literal['cliente', 'trabajador', 'administrador']
