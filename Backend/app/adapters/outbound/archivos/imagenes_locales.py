from pathlib import Path
import re
from uuid import uuid4
from app.domain.ports.catalogo.almacen_imagenes import AlmacenImagenes
from app.infrastructure.archivos import RUTA_IMAGENES
from app.adapters.outbound.archivos.validar_imagen import normalizar_imagen

# Validación por contenido y normalización: nunca confiar en nombre ni Content-Type.
class ImagenesLocales(AlmacenImagenes):
    #preparación de la carpeta
    def __init__(self, carpeta: Path):
        self.carpeta = carpeta
        #parents=True: crea tambien las carpetas superiores que falten y no genera error si ya existe
        self.carpeta.mkdir(parents=True, exist_ok=True) 

    #Validación de tamaño
    def guardar(self, contenido: bytes) -> str:
        salida = normalizar_imagen(contenido)

        # UUID impide colisiones y cambia la URL al sustituir la imagen (sin caché antigua).
        #nombre y escritura
        nombre = f"{uuid4().hex}.webp" #genera un UUID(identificador unico)
        ruta = self.carpeta / nombre    #con objetos Path, / une pares de una ruta

        try:
            #x crea un nuevo archivo y falla si ya existe, b lo escrive en mod binario
            with ruta.open("xb") as archivo:
                archivo.write(salida)
        except OSError:
            ruta.unlink(missing_ok=True)
            raise
        return f"{RUTA_IMAGENES}/{nombre}"

    def eliminar(self, referencia: str | None) -> None:
        # No borrar URLs externas, rutas arbitrarias ni archivos ajenos al almacén.
        #Comprueba que toda la referencia tenga exactamente el formato de los archivos. 
        # Evita que una referencia arbitraria se utilize para borrar archivos ajenos al almacen
        if referencia and re.fullmatch(r"/media/productos/[0-9a-f]{32}\.webp", referencia):
            (self.carpeta / referencia.rsplit("/", 1)[1]).unlink(missing_ok=True)
            
