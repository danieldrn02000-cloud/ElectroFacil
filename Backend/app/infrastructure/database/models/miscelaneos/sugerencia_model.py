from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, Index, Integer, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.database import Base


# Registro anónimo: sin usuario, correo, sesión ni claves foráneas de identidad.
class SugerenciaModel(Base):
    __tablename__ = "sugerencias"
    __table_args__ = (
        CheckConstraint("char_length(btrim(opinion)) BETWEEN 1 AND 5000", name="ck_sugerencias_opinion"),
        Index("ix_sugerencias_fecha_id", "fecha", "id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    opinion: Mapped[str] = mapped_column(Text, nullable=False)
    fecha: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
