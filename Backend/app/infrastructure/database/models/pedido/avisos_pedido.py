from sqlalchemy import Boolean, ForeignKey, Integer, text
from sqlalchemy.orm import Mapped, mapped_column
from app.infrastructure.database.database import Base

# Buzón transaccional: Redis es transporte, PostgreSQL conserva eventos y lectura por empleado.
class AvisoPedidoModel(Base):
    __tablename__ = 'avisos_pedido'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    pedido_id: Mapped[int] = mapped_column(ForeignKey('ordenes_pedido.id'), unique=True)
    publicado: Mapped[bool] = mapped_column(Boolean, server_default=text('false'), nullable=False)

class LecturaAvisosPedidoModel(Base):
    __tablename__ = 'lecturas_avisos_pedido'
    registro: Mapped[int] = mapped_column(ForeignKey('usuarios.registro'), primary_key=True)
    ultimo_evento: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text('0'))
