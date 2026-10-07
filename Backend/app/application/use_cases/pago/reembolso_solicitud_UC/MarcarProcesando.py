from app.domain.ports.pago.reembolso_solicitud_repository import ReembolsoRepository as Repository
from datetime import datetime, timezone
from decimal import Decimal

class MarcarProcesando:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, id: int):
        entidad = self.repositorio.obtener_por_id(id)
        if entidad is None:
            return None
        if entidad.estado_solicitud not in ("aceptado", "requiere_revision"):
            raise ValueError("Se requiere una solicitud aceptada o revisada")
        entidad.estado_solicitud = "procesando"
        return self.repositorio.actualizar(entidad, id)
