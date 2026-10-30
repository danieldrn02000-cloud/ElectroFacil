from io import BytesIO
from pathlib import Path
import re
import warnings
from uuid import uuid4

from PIL import Image, ImageOps, UnidentifiedImageError

from app.domain.ports.catalogo.almacen_imagenes import AlmacenImagenes
from app.infrastructure.archivos import MAX_BYTES_IMAGEN, RUTA_IMAGENES


# Validación por contenido y normalización: nunca confiar en nombre ni Content-Type.
class ImagenesLocales(AlmacenImagenes):
    #preparación de la carpeta
    def __init__(self, carpeta: Path):
        self.carpeta = carpeta
        #parents=True: crea tambien las carpetas superiores que falten y no genera error si ya existe
        self.carpeta.mkdir(parents=True, exist_ok=True) 

    #Validación de tamaño
    def guardar(self, contenido: bytes) -> str:
        #contenido son los bytes del archivo recibido
        #len(contenido) indica cuantos bytes tiene, y rechaza archivos vacioes
        if not contenido or len(contenido) > MAX_BYTES_IMAGEN:
            raise ValueError("Selecciona una imagen de hasta 5 MB.")
        
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("error", Image.DecompressionBombWarning)

                #apertura y comprobación del contenido
                #BytesIO permite tratar los bytes como un archivo abierto en memoria. Así pillow puede examinarlos antes de escribirlos en el disco
                #with se encarga de cerrar el recurso al terminar, incluso si hay error
                with Image.open(BytesIO(contenido)) as original:
                    #comprueba tipo de archivo valido, importa el formato que pillow detecta en el contenido, no el nombre o la extensión
                    if original.format not in {"JPEG", "PNG", "WEBP"}:
                        raise ValueError("Solo se admiten imágenes JPEG, PNG o WebP.")

                    #comrpueba numero de pixeles
                    if original.width * original.height > 20_000_000:
                        raise ValueError("La imagen no puede superar 20 millones de píxeles.")

                    #identifica que no sea imagen con animacion
                    if getattr(original, "is_animated", False):
                        raise ValueError("Selecciona una imagen sin animación.")

                    #comprobar integridad del archivo, deja la imagen sin pereparar para seguir procesandola, el codigo la abre nuevamente
                    original.verify()
                with Image.open(BytesIO(contenido)) as original:

                    #conversión de la imagen
                    original.load() #decodifica los datos de la imagen
                    #aplica la orientacion idicada en sus metadatos con exif_transpose()
                    imagen = ImageOps.exif_transpose(original).convert("RGBA") #convert () utiliza los canales rojo, verde, azul y transparencia
                    imagen.thumbnail((2400, 2400)) #reduce las dimensiones para que que quepan 2400 x 2400, con servando la proporción

                    #genera el archivo nuevo en memoria:
                    salida = BytesIO()
                    # Nueva imagen sin EXIF ni metadatos del archivo recibido.
                    imagen.save(salida, format="WEBP", quality=85)
        except (UnidentifiedImageError, OSError, SyntaxError,
                Image.DecompressionBombError, Image.DecompressionBombWarning) as error:
            raise ValueError("El archivo no contiene una imagen válida o está dañado.") from error

        # UUID impide colisiones y cambia la URL al sustituir la imagen (sin caché antigua).
        #nombre y escritura
        nombre = f"{uuid4().hex}.webp" #genera un UUID(identificador unico)
        ruta = self.carpeta / nombre    #con objetos Path, / une pares de una ruta

        try:
            #x crea un nuevo archivo y falla si ya existe, b lo escrive en mod binario
            with ruta.open("xb") as archivo:
                archivo.write(salida.getvalue()) 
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
            
