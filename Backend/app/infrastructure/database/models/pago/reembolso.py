from datetime import datetime, date, timezone
from decimal import Decimal
from uuid import UUID, uuid4
from sqlalchemy import Boolean, Integer, SmallInteger, String, Text, Numeric, Date, DateTime, Uuid, ForeignKey, CheckConstraint, func, text
from sqlalchemy.orm import Mapped, mapped_column
from app.infrastructure.database.database import Base

class ReembolsoModel(Base):
    __tablename__ = "reembolso"
    __table_args__ = (
        CheckConstraint('importe > 0', name="ck_reembolso_0"),
        CheckConstraint("estado_solicitud IN ('pendiente','denegado','aprobado','cancelado')", name="ck_reembolso_1"),
        CheckConstraint("codigo IS NULL OR codigo ~ '^[0-9]{6}$'", name='ck_reembolso_codigo'),
        CheckConstraint("NOT finalizado OR estado_solicitud = 'aprobado'", name='ck_reembolso_finalizado'),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    pago_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("pago_virtual.id"), nullable=True)
    importe: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    motivo: Mapped[str] = mapped_column(Text, nullable=False)
    estado_solicitud: Mapped[str] = mapped_column(String(30), nullable=False, server_default=text("'pendiente'"))
    revisado_por_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("usuarios.registro"), nullable=True)
    observacion_revision: Mapped[str | None] = mapped_column(Text, nullable=True)
    clave_idempotencia: Mapped[UUID] = mapped_column(Uuid, unique=True, nullable=False)
    mercadopago_refund_id: Mapped[str | None] = mapped_column(String(100), unique=True, nullable=True)
    status_mp: Mapped[str | None] = mapped_column(String(50), nullable=True)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    revisado_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    creado_en_mp: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    actualizado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())

    # La solicitud puede proceder de un pago físico; nunca se inventa un pago virtual.
    pedido_id: Mapped[int | None] = mapped_column(ForeignKey('ordenes_pedido.id'),nullable=True,index=True)
    detalle_pedido_id: Mapped[int | None] = mapped_column(ForeignKey('detalles_pedido.id'),nullable=True,index=True)
    metodo_devolucion: Mapped[str | None] = mapped_column(String(20),nullable=True)
    cancelado_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True),nullable=True)
    reembolsado_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True),nullable=True)
    estado_legacy: Mapped[str | None] = mapped_column(String(30),nullable=True)
    # Aprobar autoriza la devolución; finalizar registra que se entregó el dinero.
    finalizado: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text('false'))
    codigo: Mapped[str | None] = mapped_column(String(6), nullable=True)
