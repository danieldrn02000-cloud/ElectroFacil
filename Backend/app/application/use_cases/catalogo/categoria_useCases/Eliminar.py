from app.domain.ports.catalogo.categoria_repository import CategoriaRepository as Repository

class Eliminar:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, id: int):
        self.repositorio.eliminar(id)
        return {"eliminado": True}
