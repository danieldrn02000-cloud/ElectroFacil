from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean, CheckConstraint, DateTime, ForeignKey, Index, Integer, JSON, Numeric,
    String, Text, UniqueConstraint, text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING
from app.infrastructure.database.database import Base

class FranjaRecoleccionModel(Base):
    __tablename__ = "franjas_recoleccion"
    __table_args__ = (
        CheckConstraint("cupo >= 0 and cupo <6", name="ck_franjas_cupo"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    # Una franja es una ocurrencia concreta: fecha + hora, no solo día de semana.
    inicio: Mapped[datetime] = mapped_column(DateTime(timezone=True), unique=True, nullable=False)
    cupo: Mapped[int] = mapped_column(Integer, nullable=False)
    activo: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))