from app.domain.ports.catalogo.producto_repository import ProductoRepository as Repository

class Eliminar:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, id: int):
        self.repositorio.eliminar(id)
        return {"eliminado": True}
