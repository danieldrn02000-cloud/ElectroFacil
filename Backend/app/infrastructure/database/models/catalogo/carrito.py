
from datetime import datetime
from decimal import Decimal
from sqlalchemy import (
    Boolean, CheckConstraint, DateTime, ForeignKey, Index, Integer, JSON, Numeric,
    String, Text, UniqueConstraint, text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.infrastructure.database.database import Base 
from ..usuario.usuario import UsuarioModel
from .carritoItem import ItemCarritoModel
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..usuario.usuario import UsuarioModel
    from .carritoItem import ItemCarritoModel

class CarritoModel(Base):
    __tablename__ = "carritos"
    __table_args__ = (
        Index("uq_carritos_uno_activo_por_usuario", "registro_usuario", unique=True, postgresql_where=text("estado = true")),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    registro_usuario: Mapped[int] = mapped_column(
        Integer, ForeignKey("usuarios.registro", ondelete="RESTRICT"), nullable=False, index=True
    )
    estado: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=text("CURRENT_TIMESTAMP"))

    usuario: Mapped[UsuarioModel] = relationship("UsuarioModel", back_populates="carrito")
    items: Mapped[list[ItemCarritoModel]] = relationship(
        "ItemCarritoModel", back_populates="carrito", cascade="all, delete-orphan"
    )