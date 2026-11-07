from __future__ import annotations

from sqlalchemy import (
    Boolean, Computed, CheckConstraint, ForeignKey, Integer, Numeric, String, Text, text
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING #type checking es una herramienta que permite verificar el tipo de datos en tiempo de desarrollo
from app.infrastructure.database.database import Base

if TYPE_CHECKING:
    from .categoria import CategoriaModel 
    from .carritoItem import ItemCarritoModel
    #se utiliza para evitar errores de importación circular, ya que la clase Categoria también importa la clase Producto.

class ProductoModel(Base):
    __tablename__ = "productos"

    __table_args__ = (
        CheckConstraint(
            "precio >= 0",
            name="ck_productos_precio",
        ),
        CheckConstraint(
            "stock_fisico >= 0",
            name="ck_productos_stock_fisico",
        ),
        CheckConstraint(
            "stock_referencia >= 0",
            name="ck_productos_stock_referencia",
        ),
        CheckConstraint(
            "porcentaje_escasez >= 0",
            name="ck_productos_porcentaje_escasez",
        ),
        
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    categoria_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("categorias.id", ondelete="RESTRICT"),
        nullable=False,
    )

    nombre: Mapped[str] = mapped_column(String(100), nullable=False)
    # Característica técnica opcional: por ejemplo 330 Ω, 10 µF o 5 V.
    valor: Mapped[str | None] = mapped_column(String(100))

    descripcion: Mapped[str|None] = mapped_column(Text)

    precio: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False) 
    #Numeric(10, 2) indica que el valor puede tener hasta 10 dígitos en total, de los cuales 2 pueden ser decimales.

    # Columna calculada por PostgreSQL: no puede quedar obsoleta tras reservar, liberar o abastecer.
    estado: Mapped[str] = mapped_column(String(16), Computed("CASE WHEN stock_disponible <= 0 THEN 'agotado' WHEN stock_disponible < stock_referencia THEN 'escaso' ELSE 'disponible' END", persisted=True))

    activo: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("true"),
    )

    stock_fisico: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=text("0"), #server_default es un parámetro
        # indica que el valor predeterminado de la columna será 0 en el momento en que se inserte un nuevo registro.
    )

    stock_referencia: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=text("0")
    )
    stock_reservado: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=text("0")
    )
    
    stock_disponible: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=text("0")
    )

    porcentaje_escasez: Mapped[float] = mapped_column(
        Numeric(14, 2),
        nullable=False,
        server_default=text("15"),
    )
    imagen_url: Mapped[str|None] = mapped_column(Text)
    doc_tecnico_url: Mapped[str|None] = mapped_column(Text)

    categoria :Mapped[CategoriaModel] = relationship(back_populates="productos")
    items : Mapped[list[ItemCarritoModel]] = relationship(back_populates="productos")
    #esto sirve para establecer una relación entre la tabla productos y la tabla categorias,
    # lo que permite acceder a la categoría asociada a un producto específico y viceversa.
