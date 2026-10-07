from app.domain.ports.miscelaneos.notificaciones_repository import NotificacionRepository as Repository
from datetime import datetime, timezone
from decimal import Decimal

class Reintentar:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, id: int):
        entidad = self.repositorio.obtener_por_id(id)
        if entidad is None:
            return None
        if entidad.estado != "fallido" or entidad.intentos >= 5:
            raise ValueError("La notificacion no permite reintento")
        entidad.estado = "pendiente"
        return self.repositorio.actualizar(entidad, id)
