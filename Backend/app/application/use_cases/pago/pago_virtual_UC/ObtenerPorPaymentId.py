from app.domain.ports.pago.pago_virtual_repository import PagoVirtualRepository as Repository

class ObtenerPorPaymentId:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, mercadopago_payment_id: str, limite: int = 100, desplazamiento: int = 0):
        return self.repositorio.obtener_todos(limite, desplazamiento, {"mercadopago_payment_id": mercadopago_payment_id})
