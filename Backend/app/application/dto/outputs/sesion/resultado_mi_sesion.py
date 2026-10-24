from dataclasses import dataclass
from datetime import datetime


# Salida de aplicación: solo datos públicos; independiente de HTTP y SQLAlchemy.
@dataclass(frozen=True)
class ResultadoMiSesion:
    registro: int
    nombre: str
    apellidos: str
    correo: str
    rol: str
    estado: str
    cuenta_creada_en: datetime
    sesion_creada_en: datetime
    ultima_actividad_en: datetime
    expira_en: datetime
    tipo_sesion: str
