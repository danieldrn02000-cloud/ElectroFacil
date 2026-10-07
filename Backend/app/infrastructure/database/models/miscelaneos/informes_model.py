from datetime import datetime, date, timezone
from decimal import Decimal
from uuid import UUID, uuid4
from sqlalchemy import Integer, SmallInteger, String, Text, Numeric, Date, DateTime, Uuid, ForeignKey, CheckConstraint, func, text
from sqlalchemy.orm import Mapped, mapped_column
from app.infrastructure.database.database import Base

class InformeModel(Base):
    __tablename__ = "informes"
    __table_args__ = (
        CheckConstraint('fecha_final >= fecha_inicio', name="ck_informes_0"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tipo: Mapped[str] = mapped_column(String(50), nullable=False)
    archivo: Mapped[str] = mapped_column(Text, nullable=False)
    fecha_inicio: Mapped[date] = mapped_column(Date, nullable=False)
    fecha_final: Mapped[date] = mapped_column(Date, nullable=False)
    fecha_creacion: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
