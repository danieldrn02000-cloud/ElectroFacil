from app.domain.ports.catalogo.producto_repository import ProductoRepository as Repository
from app.domain.ports.catalogo.categoria_repository import CategoriaRepository

class ObtenerPorId:
    def __init__(self, repositorio: Repository, categorias: CategoriaRepository | None = None):
        self.repositorio = repositorio
        self.categorias = categorias

    def ejecutar(self, id: int):
        entidad = self.repositorio.obtener_por_id(id)
        if entidad is None or not entidad.activo:
            raise LookupError("Registro no encontrado")
        if self.categorias is not None:
            categoria = self.categorias.obtener_por_id(entidad.categoria_id)
            if categoria is None or not categoria.activa:
                raise LookupError("Registro no encontrado")
        return entidad
