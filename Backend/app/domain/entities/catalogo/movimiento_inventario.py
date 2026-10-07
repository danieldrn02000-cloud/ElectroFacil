from datetime import datetime, date, timezone
from decimal import Decimal
from uuid import UUID, uuid4

class MovimientoInventario:
    def __init__(
        self,
        producto_id: int,
        tipo: str,
        motivo: str,
        clave_operacion: str,
        delta_fisico: int = 0,
        delta_reservado: int = 0,
        responsable_registro: int | None = None,
        pedido_id: int | None = None,
        creado_en: datetime = None,
        id: int | None = None,
    ) -> None:
        self.producto_id = producto_id
        self.tipo = tipo
        self.delta_fisico = delta_fisico
        self.delta_reservado = delta_reservado
        self.motivo = motivo
        self.clave_operacion = clave_operacion
        self.responsable_registro = responsable_registro
        self.pedido_id = pedido_id
        self.creado_en = creado_en
        self.id = id
