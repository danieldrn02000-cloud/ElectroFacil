from app.domain.ports.pago.pago_virtual_repository import PagoVirtualRepository as Repository
from datetime import datetime, timezone
from decimal import Decimal

class AsignarPreferencia:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, id: int, mercadopago_preference_id: str):
        entidad = self.repositorio.obtener_por_id(id)
        if entidad is None:
            return None
        if not mercadopago_preference_id.strip():
            raise ValueError("Preferencia vacia")
        if entidad.mercadopago_preference_id not in (None, mercadopago_preference_id):
            raise ValueError("No se puede reemplazar la preferencia del intento")
        entidad.mercadopago_preference_id = mercadopago_preference_id
        return self.repositorio.actualizar(entidad, id)
