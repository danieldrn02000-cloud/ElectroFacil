from app.domain.ports.pago.pago_virtual_repository import PagoVirtualRepository as Repository
from app.domain.entities.pago.pago_virtual import PagoVirtual as Entidad
from decimal import Decimal

class Crear:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(
        self,
        pedido_id: int,
        importe: Decimal,
        external_reference: str,
        moneda: str = 'MXN',
    ) -> Entidad:
        if importe <= 0:
            raise ValueError("El importe debe ser positivo")
        entidad = Entidad(
            pedido_id=pedido_id,
            importe=importe,
            external_reference=external_reference,
            moneda=moneda,
        )
        return self.repositorio.crear(entidad)
