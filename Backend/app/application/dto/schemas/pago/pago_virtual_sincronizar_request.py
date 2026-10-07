from pydantic import BaseModel
from datetime import datetime
from decimal import Decimal

class PagoVirtualSincronizarRequest(BaseModel):
    status: str
    status_detail: str | None
    mercadopago_payment_id: str
    importe_reembolsado: Decimal
    metodo_pago_id: str | None = None
    tipo_pago_id: str | None = None
    aprobado_en: datetime | None = None
