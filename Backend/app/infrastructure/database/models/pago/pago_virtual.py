from datetime import datetime, date, timezone
from decimal import Decimal
from uuid import UUID, uuid4
from sqlalchemy import Integer, SmallInteger, String, Text, Numeric, Date, DateTime, Uuid, ForeignKey, CheckConstraint, func, text
from sqlalchemy.orm import Mapped, mapped_column
from app.infrastructure.database.database import Base

class PagoVirtualModel(Base):
    __tablename__ = "pago_virtual"
    __table_args__ = (
        CheckConstraint('importe > 0', name="ck_pago_virtual_0"),
        CheckConstraint('importe_reembolsado >= 0 AND importe_reembolsado <= importe', name="ck_pago_virtual_1"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    pedido_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("ordenes_pedido.id"), nullable=True)
    importe: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    external_reference: Mapped[str] = mapped_column(String(100), nullable=False)
    mercadopago_payment_id: Mapped[str | None] = mapped_column(String(100), unique=True, nullable=True)
    mercadopago_preference_id: Mapped[str | None] = mapped_column(String(150), nullable=True)
    status: Mapped[str | None] = mapped_column(String(50), nullable=True)
    status_detail: Mapped[str | None] = mapped_column(String(150), nullable=True)
    moneda: Mapped[str] = mapped_column(String(3), nullable=False, server_default=text("'MXN'"))
    importe_reembolsado: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, server_default=text("0"))
    metodo_pago_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    tipo_pago_id: Mapped[str | None] = mapped_column(String(50), nullable=True)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    actualizado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())
    aprobado_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
