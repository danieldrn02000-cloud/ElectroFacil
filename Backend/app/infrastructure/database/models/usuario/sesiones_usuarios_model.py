from datetime import datetime, date, timezone
from decimal import Decimal
from uuid import UUID, uuid4
from sqlalchemy import Integer, SmallInteger, String, Text, Numeric, Date, DateTime, Uuid, ForeignKey, CheckConstraint, func, text
from sqlalchemy.orm import Mapped, mapped_column
from app.infrastructure.database.database import Base

class SesionUsuarioModel(Base):
    __tablename__ = "sesiones_usuarios"
    __table_args__ = (
        CheckConstraint("tipo_sesion IN ('personal','temporal','cliente')", name="ck_sesiones_usuarios_0"),
        CheckConstraint('expira_en > creado_en', name="ck_sesiones_usuarios_1"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    usuario_registro: Mapped[int] = mapped_column(Integer, ForeignKey("usuarios.registro"))
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    expira_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    tipo_sesion: Mapped[str] = mapped_column(String(20), nullable=False)
    ultima_actividad_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    revocado_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
