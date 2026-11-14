from sqlalchemy import Integer, String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from app.infrastructure.database.database import Base


# Lista explícita de exclusiones; su administración se implementará en la siguiente etapa.
class CategoriaSinGarantiaModel(Base):
    __tablename__ = 'categorias_sin_garantia'
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nombre: Mapped[str] = mapped_column(String(100), nullable=False)
    categoria_id: Mapped[int] = mapped_column(ForeignKey('categorias.id', ondelete='RESTRICT'), nullable=False, unique=True)
