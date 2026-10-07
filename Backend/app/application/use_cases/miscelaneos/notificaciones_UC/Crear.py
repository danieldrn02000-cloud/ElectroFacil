from app.domain.ports.miscelaneos.notificaciones_repository import NotificacionRepository as Repository
from app.domain.entities.miscelaneos.notificaciones import Notificacion as Entidad
from datetime import datetime, date, timezone
from decimal import Decimal
from uuid import UUID, uuid4

class Crear:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(
        self,
        usuario_registro: int,
        tipo: str,
        destinatario: str,
        clave_evento: str,
    ) -> Entidad:
        if "@" not in destinatario or not clave_evento.strip():
            raise ValueError("Destinatario o clave del evento invalido")
        entidad = Entidad(
            usuario_registro=usuario_registro,
            tipo=tipo,
            destinatario=destinatario,
            clave_evento=clave_evento,
        )
        return self.repositorio.crear(entidad)
