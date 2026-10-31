import logging

from app.domain.ports.catalogo.almacen_iconos import AlmacenIconos
from app.domain.ports.catalogo.categoria_repository import CategoriaRepository
from app.domain.policies.permisos_catalogo import autorizar_gestion_catalogo


# Caso de uso: reemplazar un icono conservando el anterior si falla la BD.
class GuardarIcono:
    def __init__(self, repositorio: CategoriaRepository, almacen: AlmacenIconos):
        self.repositorio = repositorio
        self.almacen = almacen

    def ejecutar(self, id: int, contenido: bytes, *, rol_responsable: str):
        autorizar_gestion_catalogo(rol_responsable)
        if self.repositorio.obtener_por_id(id) is None:
            raise LookupError("Categoría no encontrada")
        referencia = self.almacen.guardar(contenido)
        try:
            categoria, anterior = self.repositorio.actualizar_icono(id, referencia)
        except Exception:
            self._limpiar(referencia)
            raise
        self._limpiar(anterior)
        return categoria

    def _limpiar(self, referencia):
        try:
            self.almacen.eliminar(referencia)
        except OSError:
            logging.getLogger(__name__).exception("No se pudo limpiar un icono técnico")
