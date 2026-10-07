from datetime import datetime
from decimal import Decimal
from uuid import UUID, uuid4

class Reembolso:
    def __init__(
        self,
        pago_id: int,
        importe: Decimal,
        motivo: str,
        estado_solicitud: str = 'solicitado',
        revisado_por_id: int | None = None,
        observacion_revision: str | None = None,
        clave_idempotencia: UUID = None,
        mercadopago_refund_id: str | None = None,
        status_mp: str | None = None,
        creado_en: datetime = None,
        revisado_en: datetime | None = None,
        creado_en_mp: datetime | None = None,
        actualizado_en: datetime = None,
        id: int | None = None,
    ) -> None:
        self.pago_id = pago_id
        self.importe = importe
        self.motivo = motivo
        self.estado_solicitud = estado_solicitud
        self.revisado_por_id = revisado_por_id
        self.observacion_revision = observacion_revision
        self.clave_idempotencia = clave_idempotencia
        self.mercadopago_refund_id = mercadopago_refund_id
        self.status_mp = status_mp
        self.creado_en = creado_en
        self.revisado_en = revisado_en
        self.creado_en_mp = creado_en_mp
        self.actualizado_en = actualizado_en
        self.id = id
