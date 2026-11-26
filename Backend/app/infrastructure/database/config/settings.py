from functools import lru_cache  #guarda configuracion en memoria para no leer .env repetidamente
from pathlib import Path  #herramienta para trabajar con rutas de archivos y carpetas
from pydantic_settings import BaseSettings, SettingsConfigDict 
from pydantic import field_validator
from app.infrastructure.database.url_conexion import normalizar_url_conexion
#baseSettings: leer y valida variables de entorno
#SettingsConfigDict: indica donde esta .env y como debe leerse

BASE_DIR= Path(__file__).resolve().parents[3] #obtiene ruta absoluta de la carpeta backend, sube tres niveles

class Settings(BaseSettings):  #hereda de BaseSettings, lo que permite a sus atributos obtener valores desde .env
    app_name:str="ElectroFacil API" #define nombre la aplicacion y tipo
    app_env: str= "development" #indica el entorno donde se ejecuta
    debug: bool= False #indica si esta activo el modo de depuracion
    database_url : str  
    @field_validator("database_url")
    @classmethod
    def controlador_postgres(cls, valor):
        return normalizar_url_conexion(valor)
    #declara la direccion de conexion a PostgreSQL
    #no tiene valor prederteminado, por lo que es obligatoria, pydantic la busca y si no existe la app mostrara error

    model_config= SettingsConfigDict( #empieza la config inicial de la clase Settings
        env_file=BASE_DIR / ".env", #indica desde donde deben leerse las variables (backend/.env)
        env_file_encoding="utf-8", #indica codificacion del archivo, utf-8 permite leer acentos,ñ etc..
        extra="ignore", #ignora variables adicionales que existan en .env pero que no esten declaradas en Settings
    )

@lru_cache #decorador, guarda el objeto de config despues de crearlo por primera vez
def get_settings() -> Settings: #crear funcion, detuve un objeto de tipo Settings
    return Settings()
#crea y devuelve la configuracion. En ese momento:
#lee .env
#convierte los valores a sus tipos
#comprueba las variables obligatorias
#produce un objeto Settings
