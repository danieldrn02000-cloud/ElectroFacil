from app.domain.ports.pago.reembolso_solicitud_repository import ReembolsoRepository as Repository
from datetime import datetime, timezone

class Aceptar:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, id: int, revisado_por_id: int, observacion_revision: str | None = None):
        entidad = self.repositorio.obtener_por_id(id)
        if entidad is None:
            return None
        if entidad.estado_solicitud != "solicitado":
            raise ValueError("Solo se puede aceptar una solicitud pendiente")
        if revisado_por_id <= 0:
            raise ValueError("Revisor invalido")
        entidad.estado_solicitud = "aceptado"
        entidad.revisado_por_id = revisado_por_id
        entidad.observacion_revision = observacion_revision
        entidad.revisado_en = datetime.now(timezone.utc)
        return self.repositorio.actualizar(entidad, id)
