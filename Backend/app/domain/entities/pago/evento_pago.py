from datetime import datetime

class EventoPago:
    def __init__(
        self,
        pago_id: int,
        accion: str,
        status: str | None = None,
        status_detail: str | None = None,
        registrado_en: datetime = None,
        id: int | None = None,
    ) -> None:
        self.pago_id = pago_id
        self.accion = accion
        self.status = status
        self.status_detail = status_detail
        self.registrado_en = registrado_en
        self.id = id
