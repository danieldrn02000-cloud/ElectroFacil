from datetime import datetime

from pydantic import BaseModel


# Contrato de respuesta HTTP; nunca contiene tokens ni hashes de contraseña.
class MiSesionResponse(BaseModel):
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
