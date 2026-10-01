
from datetime import datetime

class HistorialPedido:

    def __init__(
        self,
        orden_pedido_id: int,
        tipo_evento: str,
        clave_evento: str,
        usuario_id:  int ,
        creado_en: datetime | None = None,
        activo : bool = "activo",
        id: int | None = None,
    ) -> None:
        self.orden_pedido_id = orden_pedido_id
        self.tipo_evento = tipo_evento
        self.clave_evento = clave_evento
        self.usuario_id = usuario_id
        self.creado_en = creado_en
        self.activo = activo
        self.id = id
