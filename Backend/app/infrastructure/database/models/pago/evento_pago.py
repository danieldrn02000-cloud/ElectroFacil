from datetime import datetime, date, timezone
from decimal import Decimal
from uuid import UUID, uuid4
from sqlalchemy import Integer, SmallInteger, String, Text, Numeric, Date, DateTime, Uuid, ForeignKey, CheckConstraint, func, text
from sqlalchemy.orm import Mapped, mapped_column
from app.infrastructure.database.database import Base

class EventoPagoModel(Base):
    __tablename__ = "evento_pago"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    pago_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("pago_virtual.id"), nullable=True)
    intento_checkout_id: Mapped[str | None] = mapped_column(ForeignKey('intentos_checkout.id'), index=True)
    importe: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    clave_evento: Mapped[str | None] = mapped_column(String(150), unique=True)
    accion: Mapped[str] = mapped_column(String(100), nullable=False)
    status: Mapped[str | None] = mapped_column(String(50), nullable=True)
    status_detail: Mapped[str | None] = mapped_column(String(150), nullable=True)
    registrado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
