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
    from .detalle_pedido import DetallePedidoModel
    from ..usuario.usuario import UsuarioModel
    from ..catalogo.franja_recolecion import FranjaRecoleccionModel
    
class OrdenPedidoModel(Base):
    __tablename__ = "ordenes_pedido"
    __table_args__ = (
        CheckConstraint("total >= 0", name="ck_ordenes_total"),
        CheckConstraint("metodo_pago IN ('fisico', 'virtual')", name="ck_ordenes_metodo_pago"),
        CheckConstraint("estado_pedido IN ('pendiente', 'listo', 'cancelado', 'prorroga', 'finalizado')", name="ck_ordenes_estado_pedido"),
        CheckConstraint("estado_pago IN ('pendiente', 'rechazado', 'finalizado', 'reembolso', 'reembolso pendiente')", name="ck_ordenes_estado_pago")
        )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    registro_usuario: Mapped[int] = mapped_column(Integer, ForeignKey("usuarios.registro", ondelete="RESTRICT"), nullable=False, index=True)
    franja_id: Mapped[int] = mapped_column(Integer, ForeignKey("franjas_recoleccion.id", ondelete="RESTRICT"), nullable=False, index=True)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=text("CURRENT_TIMESTAMP"))
    metodo_pago: Mapped[str] = mapped_column(String(32), nullable=False)
    total: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    estado_pedido: Mapped[str] = mapped_column(String(32), nullable=False, server_default=text("'pendiente'"))
    estado_pago: Mapped[str] = mapped_column(String(32), nullable=False, server_default=text("'pendiente'"))
    listo_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    limite_retiro: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    limite_prorroga: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    entregado_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    cancelado_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    motivo_cancelacion: Mapped[str | None] = mapped_column(Text)
    clave_idempotencia: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    token_recoleccion_hash: Mapped[str | None] = mapped_column(String(64), unique=True, nullable=True)
    codigo_recoleccion_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)

    usuario: Mapped[UsuarioModel] = relationship("UsuarioModel")
    franja: Mapped[FranjaRecoleccionModel] = relationship("FranjaRecoleccionModel")
    detalles: Mapped[list[DetallePedidoModel]] = relationship("DetallePedidoModel", back_populates="orden")
