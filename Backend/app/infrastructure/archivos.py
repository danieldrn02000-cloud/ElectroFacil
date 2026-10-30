import os
from pathlib import Path

from dotenv import load_dotenv


# Una ruta estable, independiente de la carpeta desde la que se ejecuta Uvicorn.
load_dotenv()
CARPETA_IMAGENES = Path(os.getenv("PRODUCT_IMAGE_DIR") or
                        Path(__file__).resolve().parents[2] / "media" / "productos").resolve()
RUTA_IMAGENES = "/media/productos"
MAX_BYTES_IMAGEN = 5 * 1024 * 1024
