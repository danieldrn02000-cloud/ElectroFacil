from app.domain.ports.catalogo.movimiento_inventario_repository import MovimientoInventarioRepository as Repository

class ObtenerPorPedido:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, pedido_id: int, limite: int = 100, desplazamiento: int = 0):
        return self.repositorio.obtener_todos(limite, desplazamiento, {"pedido_id": pedido_id})
