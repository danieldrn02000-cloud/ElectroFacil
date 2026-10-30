import logging

from app.domain.ports.catalogo.almacen_documentos import AlmacenDocumentos
from app.domain.ports.catalogo.producto_repository import ProductoRepository
from app.domain.policies.permisos_catalogo import autorizar_gestion_catalogo


# Caso de uso: reemplazar un documento conservando el anterior si falla la BD.
class GuardarDocumento:
    def __init__(self, repositorio: ProductoRepository, almacen: AlmacenDocumentos):
        self.repositorio = repositorio
        self.almacen = almacen

    def ejecutar(self, id: int, contenido: bytes, *, rol_responsable: str):
        autorizar_gestion_catalogo(rol_responsable)
        if self.repositorio.obtener_por_id(id) is None:
            raise LookupError("Producto no encontrado")
        referencia = self.almacen.guardar(contenido)
        try:
            producto, anterior = self.repositorio.actualizar_documento(id, referencia)
        except Exception:
            self._limpiar(referencia)
            raise
        self._limpiar(anterior)
        return producto

    def _limpiar(self, referencia):
        try:
            self.almacen.eliminar(referencia)
        except OSError:
            logging.getLogger(__name__).exception("No se pudo limpiar un documento técnico")
