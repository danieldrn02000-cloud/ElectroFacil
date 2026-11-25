"""Almacenes del catálogo en Cloudinary; credenciales y firma solo en el backend."""
from io import BytesIO
import logging
import os
import re
from urllib.parse import unquote, urlsplit
from uuid import uuid4

import cloudinary.uploader
from app.domain.ports.catalogo.almacen_imagenes import AlmacenImagenes
from app.domain.ports.catalogo.almacen_iconos import AlmacenIconos
from app.adapters.outbound.archivos.validar_imagen import normalizar_imagen
from app.adapters.outbound.archivos.validar_icono import normalizar_icono

logger = logging.getLogger(__name__)


class ErrorCloudinary(OSError):
    def __init__(self, codigo, estado_http=502):
        super().__init__('No se pudo guardar la imagen. Inténtalo más tarde o contacta al administrador.')
        self.codigo = codigo
        self.estado_http = estado_http


class _CatalogoCloudinary:
    tipo = None
    extension = None

    def __init__(self): self._configuracion = None

    def _config(self):
        if self._configuracion is not None: return self._configuracion
        nombre, clave, secreto = (os.getenv(n, '').strip() for n in
                                  ('CLOUDINARY_CLOUD_NAME', 'CLOUDINARY_API_KEY', 'CLOUDINARY_API_SECRET'))
        if not any((nombre, clave, secreto)) and os.getenv('CLOUDINARY_URL'):
            try:
                url = urlsplit(os.environ['CLOUDINARY_URL'])
                if url.scheme != 'cloudinary' or not url.hostname or not url.username or not url.password: raise ValueError()
                nombre, clave, secreto = url.hostname, unquote(url.username), unquote(url.password)
            except ValueError:
                logger.error('Cloudinary: codigo=CLOUDINARY_CONFIGURACION_INVALIDA')
                raise ErrorCloudinary('CLOUDINARY_CONFIGURACION_INVALIDA', 503) from None
        if not all((nombre, clave, secreto)):
            faltan = [n for n,v in [('CLOUDINARY_CLOUD_NAME',nombre),('CLOUDINARY_API_KEY',clave),('CLOUDINARY_API_SECRET',secreto)] if not v]
            logger.error('Cloudinary: codigo=CLOUDINARY_CONFIGURACION_INCOMPLETA faltan=%s', ','.join(faltan))
            raise ErrorCloudinary('CLOUDINARY_CONFIGURACION_INCOMPLETA', 503)
        carpeta = os.getenv('CLOUDINARY_FOLDER', 'electrofacil').strip()
        if not re.fullmatch(r'[A-Za-z0-9_-]+', nombre) or len(carpeta)>100 or not re.fullmatch(r'[A-Za-z0-9_-]+(?:/[A-Za-z0-9_-]+)*', carpeta):
            logger.error('Cloudinary: codigo=CLOUDINARY_CONFIGURACION_INVALIDA')
            raise ErrorCloudinary('CLOUDINARY_CONFIGURACION_INVALIDA', 503)
        self._configuracion = {'cloud_name':nombre,'api_key':clave,'api_secret':secreto,'secure':True,
                              'carpeta':f'{carpeta}/{self.tipo}'}
        return self._configuracion

    def _opciones(self):
        return {k:v for k,v in self._config().items() if k!='carpeta'}

    def _identificador(self, referencia):
        if not isinstance(referencia, str): return None
        try: url = urlsplit(referencia)
        except ValueError: return None
        if url.scheme!='https' or url.netloc!='res.cloudinary.com' or url.query or url.fragment: return None
        config = self._config()
        prefijo = f'/{config["cloud_name"]}/image/upload/'
        patron = re.escape(prefijo) + r'v[0-9]+/(' + re.escape(config['carpeta']) + r'/[0-9a-f]{32})\.' + self.extension
        encontrado = re.fullmatch(patron, url.path)
        return encontrado.group(1) if encontrado else None

    def guardar(self, contenido: bytes) -> str:
        seguro = self._normalizar(contenido)
        public_id = f'{self._config()["carpeta"]}/{uuid4().hex}'
        try:
            resultado = cloudinary.uploader.upload(BytesIO(seguro), public_id=public_id, resource_type='image',
                type='upload', format=self.extension, overwrite=False, timeout=20, **self._opciones())
        except Exception as error:
            logger.error('Cloudinary: codigo=CLOUDINARY_SUBIDA_FALLIDA tipo=%s public_id=%s',type(error).__name__,public_id)
            raise ErrorCloudinary('CLOUDINARY_SUBIDA_FALLIDA') from None
        referencia = resultado.get('secure_url') if isinstance(resultado, dict) else None
        if not referencia or resultado.get('public_id')!=public_id or self._identificador(referencia)!=public_id:
            logger.error('Cloudinary: codigo=CLOUDINARY_RESPUESTA_INVALIDA public_id=%s',public_id)
            # El ID pertenece exclusivamente a este intento; no retirar imágenes ajenas.
            try: self._retirar(public_id)
            except ErrorCloudinary: pass
            raise ErrorCloudinary('CLOUDINARY_RESPUESTA_INVALIDA')
        return referencia

    def _retirar(self, public_id):
        try:
            respuesta = cloudinary.uploader.destroy(public_id, resource_type='image',type='upload',
                invalidate=True,timeout=20,**self._opciones())
            if not isinstance(respuesta,dict) or respuesta.get('result') not in {'ok','not found'}: raise ValueError()
        except Exception as error:
            logger.warning('Cloudinary: codigo=CLOUDINARY_LIMPIEZA_FALLIDA tipo=%s public_id=%s',type(error).__name__,public_id)
            raise ErrorCloudinary('CLOUDINARY_LIMPIEZA_FALLIDA') from None

    def eliminar(self, referencia):
        public_id = self._identificador(referencia)
        if public_id: self._retirar(public_id)


class ImagenesCloudinary(_CatalogoCloudinary, AlmacenImagenes):
    tipo = 'productos'
    extension = 'webp'
    _normalizar = staticmethod(normalizar_imagen)


class IconosCloudinary(_CatalogoCloudinary, AlmacenIconos):
    tipo = 'iconos'
    extension = 'svg'
    _normalizar = staticmethod(normalizar_icono)
