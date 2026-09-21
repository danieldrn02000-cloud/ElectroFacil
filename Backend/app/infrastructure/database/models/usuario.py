from datetime import datetime

from sqlalchemy import (
    Boolean, CheckConstraint, DateTime, Integer, String, func, text
)
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.database import Base

class Usuario(Base):
    __tablename__ = "usuarios"

#__table_args__ es un atributo especial que se utiliza en SQLAlchemy para definir restricciones adicionales en la tabla de base de datos. 
# En este caso, se está utilizando para agregar una restricción de verificación (CheckConstraint) que asegura que el valor de la columna "rol" solo pueda ser uno de los siguientes: 'cliente', 'trabajador' o 'administrador'. 
# Esto ayuda a mantener la integridad de los datos y evita que se inserten valores no válidos en la columna "rol".
    __table_args__ = (
        CheckConstraint(
            "rol IN ('cliente', 'trabajador', 'administrador')",
            name="ck_usuarios_rol",
        ),
        #restriccion de que el registro sea de 8 digitos y que no sea negativo
        CheckConstraint(
            "registro >= 10000000 AND registro <= 99999999",
            name="ck_usuarios_registro",
        ),
    )

#mapped es un tipo de dato que se utiliza en SQLAlchemy para definir columnas en una tabla de base de datos.
# Se utiliza junto con mapped_column para especificar el tipo de dato y las restricciones de la columna. 
#mapped[int] indica que la columna es de tipo entero, mapped[str] indica que la columna es de tipo cadena de texto, 
# mapped[bool] indica que la columna es de tipo booleano y mapped[datetime] indica que la columna es de tipo fecha y hora.
#mapped_column configura como sera la columna en la base de datos
# se le puede pasar el tipo de dato, si es nula o no, si es unica o no, si es llave primaria o no, entre otras cosas.
    registro: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=False,
    )

    nombre: Mapped[str] = mapped_column(String(100), nullable=False)
    apellidos: Mapped[str] = mapped_column(String(100), nullable=False)

    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    correo: Mapped[str] = mapped_column(
        String(254),
        nullable=False,
        unique=True,
    )

    rol: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default=text("'cliente'"),
    )

    estado: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("true"),
    )

#esta columna almacena la fecha y hora en que se creó el registro del usuario en la base de datos.
#timezone es un parámetro que indica si se debe almacenar la información de la zona horaria junto con la fecha y hora.
#server_default=func.now() es un parámetro que indica que el valor predeterminado de la columna será la fecha y hora actual del servidor en el momento en que se inserte un nuevo registro.
# su formato es aa-mm-dd hh:mm:ss.uuuuuu+zz:zz, donde aa es el año, mm es el mes, dd es el día, hh es la hora, mm es el minuto, ss es el segundo, uuuuuu son los microsegundos y zz:zz es la zona horaria.
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )