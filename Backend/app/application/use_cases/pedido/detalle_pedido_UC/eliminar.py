from app.domain.ports.pedido.detalle_pedido_repository import DetallePedidoRepository as Repository

class Eliminar:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, id: int):
        self.repositorio.eliminar(id)
        return {"eliminado": True}
