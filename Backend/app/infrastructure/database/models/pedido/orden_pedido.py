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
        Index('ix_pedidos_informe_creacion', 'creado_en'),
        Index('ix_pedidos_informe_entrega', 'entregado_en'),
        Index('ix_pedidos_informe_cancelacion', 'cancelado_en'),
        Index('ix_pedidos_proximo_recordatorio', 'proximo_recordatorio_en'),
        Index('ix_pedidos_proximo_vencimiento', 'proximo_vencimiento_en'),
        Index("ix_pedidos_vencimientos", "limite_retiro", "limite_prorroga", postgresql_where=text("estado_pedido IN ('pendiente','listo','prorroga')")),
        CheckConstraint("total >= 0", name="ck_ordenes_total"),
        CheckConstraint("metodo_pago IN ('fisico', 'virtual', 'pago fisico con tarjeta', 'pago fisico con efectivo')", name="ck_ordenes_metodo_pago"),
        CheckConstraint("franja_id IS NOT NULL OR metodo_pago IN ('pago fisico con tarjeta', 'pago fisico con efectivo')", name="ck_pedido_franja_mostrador"),
        UniqueConstraint("carrito_id", name="uq_pedido_carrito"),
        CheckConstraint("estado_pedido IN ('pendiente', 'listo', 'cancelado', 'prorroga', 'finalizado', 'mostrador')", name="ck_ordenes_estado_pedido"),
        CheckConstraint("estado_pago IN ('pendiente', 'rechazado', 'finalizado', 'reembolso', 'reembolso pendiente', 'devolucion completada')", name="ck_ordenes_estado_pago")
        )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    registro_usuario: Mapped[int] = mapped_column(Integer, ForeignKey("usuarios.registro", ondelete="RESTRICT"), nullable=False, index=True)
    franja_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("franjas_recoleccion.id", ondelete="RESTRICT"), nullable=True, index=True)
    # Un carrito vendido solo puede originar un pedido; los pedidos antiguos conservan NULL.
    carrito_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("carritos.id", name="fk_pedido_carrito_origen", ondelete="RESTRICT"), nullable=True)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=text("CURRENT_TIMESTAMP"))
    metodo_pago: Mapped[str] = mapped_column(String(32), nullable=False)
    total: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    estado_pedido: Mapped[str] = mapped_column(String(32), nullable=False, server_default=text("'pendiente'"))
    estado_pago: Mapped[str] = mapped_column(String(32), nullable=False, server_default=text("'pendiente'"))
    fecha_programada: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), index=True)
    reprogramado_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    listo_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    limite_retiro: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    limite_prorroga: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    proximo_recordatorio_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    proximo_vencimiento_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    entregado_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    cancelado_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    motivo_cancelacion: Mapped[str | None] = mapped_column(Text)
    clave_idempotencia: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    token_recoleccion_hash: Mapped[str | None] = mapped_column(String(64), unique=True, nullable=True)
    codigo_recoleccion_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    recoleccion_cifrada: Mapped[str | None] = mapped_column(Text, nullable=True)
    intentos_recoleccion: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text('0'))
    recoleccion_bloqueada_hasta: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    devolucion_cifrada: Mapped[str | None] = mapped_column(Text)
    importe_devolucion: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    devuelto_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    intentos_devolucion: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text('0'))
    devolucion_bloqueada_hasta: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    usuario: Mapped[UsuarioModel] = relationship("UsuarioModel")
    franja: Mapped[FranjaRecoleccionModel] = relationship("FranjaRecoleccionModel")
    detalles: Mapped[list[DetallePedidoModel]] = relationship("DetallePedidoModel", back_populates="orden")
