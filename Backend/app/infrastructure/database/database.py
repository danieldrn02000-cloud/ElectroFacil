import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from pathlib import Path
from app.infrastructure.database.url_conexion import normalizar_url_conexion

BASE_DIR = Path(__file__).resolve().parents[3]
load_dotenv(BASE_DIR / ".env")

DATABASE_URL= os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL no esta configurada")

DATABASE_URL = normalizar_url_conexion(DATABASE_URL)

#engine adminsitra las conexiones a la base de datos
#es la pieza que permite a SQLAlchemy interactuar con la base de datos, enviar consultas y recibir resultados.
engine = create_engine(   
    DATABASE_URL,
    hide_parameters=True, # No imprimir datos de registro ni hashes en las consultas.
    echo = False,
    #echo =True, significa que SQLAlchemy imprimirá en la consola todas las consultas SQL generadas y ejecutadas por el motor.
    # Esto es útil para depuración y seguimiento de las operaciones realizadas en la base de datos.
)

#La sesion es el objeto que utiliza el codigo para consultar productos, guardar cambios y administrar transacciones.
SessionLocal= sessionmaker(
    bind=engine,
    #bind=engine, indica que la sesión utilizará el motor de base de datos previamente configurado para ejecutar consultas y transacciones.
    autoflush=False,
    #autoflush=False, significa que los cambios realizados en los objetos de la sesión no se enviarán automáticamente a la base de datos hasta que se llame explícitamente a session.commit() o session.flush().
    autocommit=False,
    #autocommit=False, indica que la sesión no realizará automáticamente confirmaciones de transacciones después de cada operación. 
    #En su lugar, se requiere que el desarrollador llame explícitamente a session.commit() para confirmar los cambios realizados en la base de datos.
)

class Base(DeclarativeBase):
    pass
