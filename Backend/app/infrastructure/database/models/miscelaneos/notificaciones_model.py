from datetime import datetime, date, timezone
from decimal import Decimal
from uuid import UUID, uuid4
from sqlalchemy import Integer, SmallInteger, String, Text, Numeric, Date, DateTime, Uuid, ForeignKey, CheckConstraint, func, text, JSON, Index
from sqlalchemy.orm import Mapped, mapped_column
from app.infrastructure.database.database import Base

class NotificacionModel(Base):
    __tablename__ = "notificaciones"
    __table_args__ = (
        Index('ix_notificaciones_agenda', 'tipo', 'estado', 'proximo_intento_en'),
        CheckConstraint("estado IN ('pendiente','fallido','enviado')", name="ck_notificaciones_0"),
        CheckConstraint('intentos BETWEEN 0 AND 5', name="ck_notificaciones_1"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    usuario_registro: Mapped[int | None] = mapped_column(Integer, ForeignKey("usuarios.registro"), nullable=True)
    tipo: Mapped[str] = mapped_column(String(50), nullable=False)
    destinatario: Mapped[str] = mapped_column(String(254), nullable=False)
    clave_evento: Mapped[str] = mapped_column(String(150), unique=True, nullable=False)
    estado: Mapped[str] = mapped_column(String(20), nullable=False, server_default=text("'pendiente'"))
    intentos: Mapped[int] = mapped_column(SmallInteger, nullable=False, server_default=text("0"))
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    ultimo_intento_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    proximo_intento_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True, server_default=func.now())
    enviado_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    error: Mapped[str | None] = mapped_column(Text, nullable=True)
    # Motivo y datos del aviso administrativo, necesarios para reintentar sin cambiar su contenido.
    contexto: Mapped[dict | None] = mapped_column(JSON(none_as_null=True), nullable=True)
