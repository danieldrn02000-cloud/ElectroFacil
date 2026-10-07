from app.domain.ports.pago.pago_virtual_repository import PagoVirtualRepository as Repository

class ObtenerPorId:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, id: int):
        return self.repositorio.obtener_por_id(id)
