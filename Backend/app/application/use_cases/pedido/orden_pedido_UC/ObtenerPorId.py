from app.domain.ports.pedido.orden_pedido_repository import OrdenPedidoRepository as Repository

class ObtenerPorId:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, id: int):
        entidad = self.repositorio.obtener_por_id(id)
        if entidad is None:
            raise LookupError("Registro no encontrado")
        return entidad
