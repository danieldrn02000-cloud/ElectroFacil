from app.domain.ports.catalogo.categoria_repository import CategoriaRepository as Repository

class ObtenerPorId:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, id: int):
        entidad = self.repositorio.obtener_por_id(id)
        if entidad is None or not entidad.activa:
            raise LookupError("Registro no encontrado")
        return entidad
