"""Entidad de dominio. La persistencia corresponde a los adaptadores."""
from __future__ import annotations

from datetime import datetime
from decimal import Decimal


class DetallePedido:

    def __init__(
        self,
        orden_pedido_id: int,
        producto_id: int,
        cantidad: int,
        precio_unitario: Decimal,
        nombre_producto: str,
        activo : bool = "activo",
        id: int | None = None,
    ) -> None:
        self.orden_pedido_id = orden_pedido_id
        self.producto_id = producto_id
        self.cantidad = cantidad
        self.precio_unitario = precio_unitario
        self.nombre_producto = nombre_producto
        self.activo = activo
        self.id = id

    @property
    def subtotal(self) -> Decimal:
        return self.cantidad * self.precio_unitario
