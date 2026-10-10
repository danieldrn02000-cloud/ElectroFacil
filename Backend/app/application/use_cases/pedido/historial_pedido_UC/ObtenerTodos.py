from app.domain.ports.pedido.historial_pedido_repository import HistorialPedidoRepository as Repository

class ObtenerTodos:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, limite=100, desplazamiento=0, filtros=None):
        return self.repositorio.obtener_todos(limite, desplazamiento, filtros)
