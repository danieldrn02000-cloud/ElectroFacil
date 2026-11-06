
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
    from .orden_pedido import OrdenPedidoModel
    from ..usuario.usuario import UsuarioModel

class HistorialPedidoModel(Base):
    __tablename__ = "historial_pedido"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    orden_pedido_id: Mapped[int] = mapped_column(Integer, ForeignKey("ordenes_pedido.id", ondelete="RESTRICT"), nullable=False, index=True)
    tipo_evento: Mapped[str] = mapped_column(String(50), nullable=False)
    usuario_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("usuarios.registro", ondelete="RESTRICT"), nullable=True, index=True)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=text("CURRENT_TIMESTAMP"))
    clave_evento: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    activo : Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))

    orden: Mapped[OrdenPedidoModel] = relationship("OrdenPedidoModel")
    actor: Mapped[UsuarioModel ] = relationship("UsuarioModel")
