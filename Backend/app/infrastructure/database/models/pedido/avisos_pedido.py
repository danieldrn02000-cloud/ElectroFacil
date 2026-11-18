from sqlalchemy import Boolean, CheckConstraint, ForeignKey, Integer, String, UniqueConstraint, text
from sqlalchemy.orm import Mapped, mapped_column
from app.infrastructure.database.database import Base

# Registro durable de nuevos pedidos y lectura individual del personal.
class AvisoPedidoModel(Base):
    __tablename__ = 'avisos_pedido'
    __table_args__ = (UniqueConstraint('pedido_id', 'tipo', name='uq_aviso_pedido_tipo'),
        CheckConstraint("tipo IN ('nuevo', 'cancelado', 'reprogramado')", name='ck_aviso_pedido_tipo'))
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    pedido_id: Mapped[int] = mapped_column(ForeignKey('ordenes_pedido.id'))
    tipo: Mapped[str] = mapped_column(String(16), nullable=False, server_default=text("'nuevo'"))

class LecturaAvisosPedidoModel(Base):
    __tablename__ = 'lecturas_avisos_pedido'
    registro: Mapped[int] = mapped_column(ForeignKey('usuarios.registro'), primary_key=True)
    ultimo_evento: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text('0'))

# Avisos de preparación propios del cliente; no comparten el cursor del personal.
class AvisoPedidoListoModel(Base):
    __tablename__ = 'avisos_pedido_listo'
    __table_args__ = (CheckConstraint("tipo IN ('listo', 'cancelado')", name='ck_aviso_cliente_tipo'),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    pedido_id: Mapped[int] = mapped_column(ForeignKey('ordenes_pedido.id'), index=True)
    registro_usuario: Mapped[int] = mapped_column(ForeignKey('usuarios.registro'), index=True)
    visto: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text('false'))
    tipo: Mapped[str] = mapped_column(String(16), nullable=False, server_default=text("'listo'"))
