from datetime import datetime
from sqlalchemy import String, Integer, DateTime, JSON, CheckConstraint, UniqueConstraint, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from app.infrastructure.database.database import Base


# Los datos contienen exclusivamente el hash Argon2id, nunca la contraseña en claro.
class RegistroPendienteModel(Base):
    __tablename__ = "registros_pendientes"
    __table_args__ = (
        CheckConstraint("intentos BETWEEN 0 AND 5 AND envios BETWEEN 0 AND 5", name="ck_registro_limites"),
        CheckConstraint("proposito IN ('registro', 'alta_usuario', 'recuperar_password')", name="ck_pendiente_proposito"),
        UniqueConstraint("registro", "proposito", name="uq_pendiente_registro_proposito"),
        UniqueConstraint("recuperacion_hash", name="uq_pendiente_recuperacion"),
    )
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    registro: Mapped[int] = mapped_column(Integer, nullable=False)
    correo: Mapped[str] = mapped_column(String(254), nullable=False)
    datos: Mapped[dict] = mapped_column(JSON, nullable=False)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    codigo_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    expira_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    ultimo_envio_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    ventana_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    envios: Mapped[int] = mapped_column(Integer, nullable=False)
    intentos: Mapped[int] = mapped_column(Integer, nullable=False)
    bloqueado_hasta: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    consumido_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # Cada código queda ligado a su operación; el alta administrativa también a su autor.
    proposito: Mapped[str] = mapped_column(String(30), nullable=False, server_default="registro")
    actor_registro: Mapped[int | None] = mapped_column(ForeignKey("usuarios.registro", name="fk_pendiente_actor"))
    verificado_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    recuperacion_hash: Mapped[str | None] = mapped_column(String(64))
    recuperacion_expira_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
