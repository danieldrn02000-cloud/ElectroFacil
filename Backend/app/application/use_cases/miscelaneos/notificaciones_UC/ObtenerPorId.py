from app.domain.ports.miscelaneos.notificaciones_repository import NotificacionRepository as Repository
from app.domain.entities.miscelaneos.notificaciones import Notificacion as Entidad
from datetime import datetime, date, timezone
from decimal import Decimal
from uuid import UUID, uuid4

class ObtenerPorId:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, id: int):
        return self.repositorio.obtener_por_id(id)
