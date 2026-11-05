from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean, CheckConstraint, DateTime, ForeignKey, Index, Integer, JSON, Numeric,
    String, Text, UniqueConstraint, text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.database.database import Base
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .detalle_pedido import ProductoModel
    from .orden_pedido import OrdenPedidoModel

class DetallePedidoModel(Base):
    __tablename__ = "detalles_pedido"
    __table_args__ = (
        CheckConstraint("cantidad > 0", name="ck_detalles_pedido_cantidad"),
        CheckConstraint("precio_unitario >= 0", name="ck_detalles_pedido_precio"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    orden_pedido_id: Mapped[int] = mapped_column(Integer, ForeignKey("ordenes_pedido.id", ondelete="RESTRICT"), nullable=False, index=True)
    producto_id: Mapped[int] = mapped_column(Integer, ForeignKey("productos.id", ondelete="RESTRICT"), nullable=False)
    cantidad: Mapped[int] = mapped_column(Integer, nullable=False)
    precio_unitario: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    nombre_producto: Mapped[str] = mapped_column(String(100), nullable=False)
    activo : Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    listo: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    # subtotal = cantidad * precio_unitario; no se duplica en una columna.

    orden: Mapped[OrdenPedidoModel] = relationship("OrdenPedidoModel", back_populates="detalles")
    producto: Mapped[ProductoModel] = relationship("ProductoModel")
