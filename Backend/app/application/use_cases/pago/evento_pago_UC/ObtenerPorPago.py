from app.domain.ports.pago.evento_pago_repository import EventoPagoRepository as Repository

class ObtenerPorPago:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, pago_id: int, limite: int = 100, desplazamiento: int = 0):
        return self.repositorio.obtener_todos(limite, desplazamiento, {"pago_id": pago_id})
