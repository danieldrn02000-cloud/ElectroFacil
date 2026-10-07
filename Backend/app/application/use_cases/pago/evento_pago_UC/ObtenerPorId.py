from app.domain.ports.pago.evento_pago_repository import EventoPagoRepository as Repository
from app.domain.entities.pago.evento_pago import EventoPago as Entidad

class ObtenerPorId:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, id: int):
        return self.repositorio.obtener_por_id(id)
