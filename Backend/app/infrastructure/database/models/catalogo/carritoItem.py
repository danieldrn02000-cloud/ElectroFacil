from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING
from sqlalchemy import (
    Boolean, CheckConstraint, DateTime, ForeignKey, Index, Integer, JSON, Numeric,
    String, Text, UniqueConstraint, text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.infrastructure.database.database import Base 

if TYPE_CHECKING:
    from .producto import ProductoModel 
    from .carrito import CarritoModel

class ItemCarritoModel(Base):
    __tablename__ = "items_carrito"
    __table_args__ = (
        UniqueConstraint("carrito_id", "producto_id", name="uq_items_carrito_producto"),
        CheckConstraint("cantidad > 0", name="ck_items_carrito_cantidad"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    carrito_id: Mapped[int] = mapped_column(Integer, ForeignKey("carritos.id", ondelete="CASCADE"), nullable=False)
    producto_id: Mapped[int] = mapped_column(Integer, ForeignKey("productos.id", ondelete="RESTRICT"), nullable=False)
    cantidad: Mapped[int] = mapped_column(Integer, nullable=False)
    activo : Mapped[bool] = mapped_column(Boolean,server_default=text("true" ), nullable=False)

    carrito: Mapped[CarritoModel] = relationship("CarritoModel", back_populates="items")
    productos: Mapped[ProductoModel] = relationship("ProductoModel", back_populates="items" )
