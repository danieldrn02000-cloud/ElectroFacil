from app.domain.ports.pedido.franja_recoleccion_repository import FranjaRecoleccionRepository as Repository

class Eliminar:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, id: int):
        self.repositorio.eliminar(id)
        return {"eliminado": True}
