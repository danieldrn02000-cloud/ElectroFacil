from pydantic import BaseModel, ConfigDict

class HistorialPedidoRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    orden_pedido_id: int
    tipo_evento: str
    clave_evento: str
    usuario_id: int
