from app.domain.ports.pago.evento_pago_repository import EventoPagoRepository as Repository
from app.domain.entities.pago.evento_pago import EventoPago as Entidad

class Crear:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(
        self,
        pago_id: int,
        accion: str,
        status: str | None = None,
        status_detail: str | None = None,
    ) -> Entidad:
        entidad = Entidad(
            pago_id=pago_id,
            accion=accion,
            status=status,
            status_detail=status_detail,
        )
        return self.repositorio.crear(entidad)
