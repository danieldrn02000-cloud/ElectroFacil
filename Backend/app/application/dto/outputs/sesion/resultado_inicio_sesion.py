from dataclasses import dataclass, field
from datetime import datetime

#generacion automatica de dataclass, @frozen impide reasignar sus campos despues de crearlo.
@dataclass(frozen=True)
class ResultadoInicioSesion:
    token: str = field(repr=False)  #repr=false evita que el token apareza al imprimir la representación del DTO.
    sesion_id: int
    usuario_registro: int
    rol: str
    tipo_sesion: str
    expira_en: datetime
    