from sqlalchemy import Boolean, ForeignKey, Integer, text
from sqlalchemy.orm import Mapped, mapped_column
from app.infrastructure.database.database import Base

# Registro durable de nuevos pedidos y lectura individual del personal.
class AvisoPedidoModel(Base):
    __tablename__ = 'avisos_pedido'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    pedido_id: Mapped[int] = mapped_column(ForeignKey('ordenes_pedido.id'), unique=True)

class LecturaAvisosPedidoModel(Base):
    __tablename__ = 'lecturas_avisos_pedido'
    registro: Mapped[int] = mapped_column(ForeignKey('usuarios.registro'), primary_key=True)
    ultimo_evento: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text('0'))

# Avisos de preparación propios del cliente; no comparten el cursor del personal.
class AvisoPedidoListoModel(Base):
    __tablename__ = 'avisos_pedido_listo'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    pedido_id: Mapped[int] = mapped_column(ForeignKey('ordenes_pedido.id'), unique=True)
    registro_usuario: Mapped[int] = mapped_column(ForeignKey('usuarios.registro'), index=True)
    visto: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text('false'))
