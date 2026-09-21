from sqlalchemy import (
    Boolean, Integer, Numeric, String, Text, text
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING #type checking es una herramienta que permite verificar el tipo de datos en tiempo de desarrollo 
#pero no afecta el rendimiento en tiempo de ejecución.
from app.infrastructure.database.database import Base
from app.infrastructure.database.models.producto import Producto

if TYPE_CHECKING:
    from .producto import Producto 
    #se utiliza para evitar errores de importación circular, ya que la clase Producto también importa la clase Categoria.

class CategoriaModel(Base):
    __tablename__ = "categorias"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    nombre: Mapped[str] = mapped_column(String(100), nullable=False)

    descripcion: Mapped[str|None] = mapped_column(Text)

    activa: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("true"),)

    productos : Mapped[list[Producto]] = relationship(back_populates="categoria",)
    #back_populates es un parámetro que se utiliza para establecer una relación bidireccional entre dos tablas en SQLAlchemy.
    #productos es una relación de uno a muchos entre la tabla categorias y la tabla productos. 
    # No es una tabla en si misma, sino que es una forma de acceder a los productos asociados a una categoría específica.