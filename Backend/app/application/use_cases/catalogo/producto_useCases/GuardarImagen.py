import logging

from app.domain.ports.catalogo.almacen_imagenes import AlmacenImagenes
from app.domain.ports.catalogo.producto_repository import ProductoRepository
from app.domain.policies.permisos_catalogo import autorizar_gestion_catalogo

# Coordinación de permisos, archivo y referencia única del producto.
class GuardarImagen:
    def __init__(self, repositorio: ProductoRepository, almacen: AlmacenImagenes):
        self.repositorio = repositorio
        self.almacen = almacen #valida, guarda y elimina imagenes

    #* oblifa a enviar el rol mediante su nombre    
    def ejecutar(self, id: int, contenido: bytes, *, rol_responsable: str):

        autorizar_gestion_catalogo(rol_responsable)

        if self.repositorio.obtener_por_id(id) is None:
            raise LookupError("Producto no encontrado")
        #guardar el nuevo archivo:
        referencia = self.almacen.guardar(contenido)

        #actualiza postgres y cacha errores
        try:
            producto, anterior = self.repositorio.actualizar_imagen(id, referencia)
        except Exception:
            self._limpiar(referencia)
            raise
        # Solo después del commit: si falla la limpieza, la imagen actual sigue disponible.
        self._limpiar(anterior)
        return producto

    def _limpiar(self, referencia):
        try:
            self.almacen.eliminar(referencia)
        except OSError:
            logging.getLogger(__name__).exception("No se pudo limpiar una imagen de producto")
