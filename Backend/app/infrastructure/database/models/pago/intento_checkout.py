from sqlalchemy import String, Integer, Numeric, DateTime, ForeignKey, JSON, func, Index
from sqlalchemy.orm import Mapped, mapped_column
from app.infrastructure.database.database import Base

# Intento y reserva previos al pedido comercial; nunca se guardan datos de tarjeta.
class IntentoCheckoutModel(Base):
    __tablename__ = 'intentos_checkout'
    __table_args__ = (Index('ix_checkout_cancelaciones_agenda', 'estado', 'proxima_revision_en'),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    registro: Mapped[int] = mapped_column(ForeignKey('usuarios.registro'), index=True)
    carrito_id: Mapped[int] = mapped_column(ForeignKey('carritos.id'), index=True)
    franja_id: Mapped[int] = mapped_column(ForeignKey('franjas_recoleccion.id'))
    fecha_programada: Mapped[object] = mapped_column(DateTime(timezone=True))
    total: Mapped[object] = mapped_column(Numeric(12,2))
    items: Mapped[list] = mapped_column(JSON)
    estado: Mapped[str] = mapped_column(String(30), default='pendiente')
    preference_id: Mapped[str | None] = mapped_column(String(150))
    checkout_url: Mapped[str | None] = mapped_column(String(1000))
    payment_id: Mapped[str | None] = mapped_column(String(100), unique=True)
    rechazo_ignorado: Mapped[str | None] = mapped_column(String(100))
    pedido_id: Mapped[int | None] = mapped_column(ForeignKey('ordenes_pedido.id'))
    # Pedido existente cuyo método cambiará solo cuando se confirme el cobro.
    pedido_objetivo_id: Mapped[int | None] = mapped_column(ForeignKey('ordenes_pedido.id'), index=True)
    cancelacion_solicitada_en: Mapped[object | None] = mapped_column(DateTime(timezone=True), nullable=True)
    proxima_revision_en: Mapped[object | None] = mapped_column(DateTime(timezone=True), nullable=True)
    intentos_conciliacion: Mapped[int] = mapped_column(Integer, default=0, server_default='0')
    reservas_liberadas_en: Mapped[object | None] = mapped_column(DateTime(timezone=True), nullable=True)
    creado_en: Mapped[object] = mapped_column(DateTime(timezone=True), server_default=func.now())
