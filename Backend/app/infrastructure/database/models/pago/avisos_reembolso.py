from sqlalchemy import ForeignKey, Integer, text
from sqlalchemy.orm import Mapped, mapped_column
from app.infrastructure.database.database import Base


# El cursor de reembolsos es independiente del de pedidos y pertenece a cada trabajador.
class AvisoReembolsoModel(Base):
    __tablename__ = 'avisos_reembolso'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    reembolso_id: Mapped[int] = mapped_column(ForeignKey('reembolso.id'), nullable=False, unique=True)


class LecturaAvisosReembolsoModel(Base):
    __tablename__ = 'lecturas_avisos_reembolso'
    registro: Mapped[int] = mapped_column(ForeignKey('usuarios.registro'), primary_key=True)
    ultimo_evento: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text('0'))
