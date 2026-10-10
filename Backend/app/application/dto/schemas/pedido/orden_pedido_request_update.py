from pydantic import BaseModel, ConfigDict

class OrdenPedidoRequestUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    estado_pedido: str | None = None
    estado_pago: str | None = None
    motivo_cancelacion: str | None = None
