from datetime import datetime, date, timezone
from decimal import Decimal
from uuid import UUID, uuid4

class PagoVirtual:
    def __init__(
        self,
        pedido_id: int,
        importe: Decimal,
        external_reference: str,
        mercadopago_payment_id: str | None = None,
        mercadopago_preference_id: str | None = None,
        status: str | None = None,
        status_detail: str | None = None,
        moneda: str = 'MXN',
        importe_reembolsado: Decimal = Decimal("0"),
        metodo_pago_id: str | None = None,
        tipo_pago_id: str | None = None,
        creado_en: datetime = None,
        actualizado_en: datetime = None,
        aprobado_en: datetime | None = None,
        id: int | None = None,
    ) -> None:
        self.pedido_id = pedido_id
        self.importe = importe
        self.external_reference = external_reference
        self.mercadopago_payment_id = mercadopago_payment_id
        self.mercadopago_preference_id = mercadopago_preference_id
        self.status = status
        self.status_detail = status_detail
        self.moneda = moneda
        self.importe_reembolsado = importe_reembolsado
        self.metodo_pago_id = metodo_pago_id
        self.tipo_pago_id = tipo_pago_id
        self.creado_en = creado_en
        self.actualizado_en = actualizado_en
        self.aprobado_en = aprobado_en
        self.id = id
