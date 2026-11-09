import base64
from io import BytesIO
import qrcode
from qrcode.image.svg import SvgPathFillImage

# El QR solo representa el token: generar una imagen no autoriza la entrega.
def imagen_qr(contenido):
    imagen = qrcode.make(contenido, image_factory=SvgPathFillImage, border=4, box_size=10)
    
    salida = BytesIO() 
    imagen.save(salida)
    return 'data:image/svg+xml;base64,' + base64.b64encode(salida.getvalue()).decode()
