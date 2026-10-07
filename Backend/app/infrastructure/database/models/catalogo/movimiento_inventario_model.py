from datetime import datetime, date, timezone
from decimal import Decimal
from uuid import UUID, uuid4
from sqlalchemy import Integer, SmallInteger, String, Text, Numeric, Date, DateTime, Uuid, ForeignKey, CheckConstraint, func, text
from sqlalchemy.orm import Mapped, mapped_column
from app.infrastructure.database.database import Base

class MovimientoInventarioModel(Base):
    __tablename__ = "movimiento_inventario"
    __table_args__ = (
        CheckConstraint('delta_fisico <> 0 OR delta_reservado <> 0', name="ck_movimiento_inventario_0"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    producto_id: Mapped[int] = mapped_column(Integer, ForeignKey("productos.id"))
    tipo: Mapped[str] = mapped_column(String(30), nullable=False)
    delta_fisico: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    delta_reservado: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    motivo: Mapped[str] = mapped_column(Text, nullable=False)
    clave_operacion: Mapped[str] = mapped_column(String(150), unique=True, nullable=False)
    responsable_registro: Mapped[int | None] = mapped_column(Integer, ForeignKey("usuarios.registro"), nullable=True)
    pedido_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("ordenes_pedido.id"), nullable=True)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
