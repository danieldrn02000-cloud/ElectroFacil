from app.domain.ports.pago.reembolso_solicitud_repository import ReembolsoRepository as Repository
from datetime import datetime, timezone
from decimal import Decimal

class RegistrarResultado:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, id: int, status_mp: str, mercadopago_refund_id: str | None = None, creado_en_mp: datetime | None = None, observacion_revision: str | None = None):
        entidad = self.repositorio.obtener_por_id(id)
        if entidad is None:
            return None
        if entidad.estado_solicitud not in ("procesando", "requiere_revision"):
            raise ValueError("La solicitud no esta en procesamiento")
        if status_mp == "approved" and not mercadopago_refund_id:
            raise ValueError("Se requiere el identificador de la devolucion")
        if entidad.mercadopago_refund_id not in (None, mercadopago_refund_id):
            raise ValueError("No se puede reemplazar el identificador del reembolso")
        entidad.status_mp = status_mp
        entidad.mercadopago_refund_id = mercadopago_refund_id
        entidad.creado_en_mp = creado_en_mp
        entidad.observacion_revision = observacion_revision
        entidad.estado_solicitud = "completado" if status_mp == "approved" else "requiere_revision"
        return self.repositorio.actualizar(entidad, id)
