import os
from pathlib import Path

from dotenv import load_dotenv


# Una ruta estable, independiente de la carpeta desde la que se ejecuta Uvicorn.
load_dotenv() 

#busca una carpeta configurada por mi.. SI la variable no existe o está vacia, utiliza la ruta predeterminada
CARPETA_IMAGENES = Path(os.getenv("PRODUCT_IMAGE_DIR") or
                        Path(__file__).resolve().parents[2] / "media" / "productos").resolve()

#Ruta http desde la que static files sirve los archivos es diferente porque permtite acceder a ellos mediante una URL
RUTA_IMAGENES = "/media/productos"
#limite:
MAX_BYTES_IMAGEN = 5 * 1024 * 1024

# Documentos técnicos: almacenamiento persistente separado de las imágenes.
CARPETA_DOCUMENTOS = Path(os.getenv("PRODUCT_DOCUMENT_DIR") or
                         Path(__file__).resolve().parents[2] / "media" / "documentos").resolve()
RUTA_DOCUMENTOS = "/media/documentos"
MAX_BYTES_DOCUMENTO = 10 * 1024 * 1024
