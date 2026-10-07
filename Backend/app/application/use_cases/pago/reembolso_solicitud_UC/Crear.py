from app.domain.ports.pago.reembolso_solicitud_repository import ReembolsoRepository as Repository
from app.domain.entities.pago.reembolso import Reembolso as Entidad
from datetime import datetime, date, timezone
from decimal import Decimal
from uuid import UUID, uuid4

class Crear:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(
        self,
        pago_id: int,
        importe: Decimal,
        motivo: str,
    ) -> Entidad:
        if importe <= 0 or not motivo.strip():
            raise ValueError("Importe o motivo invalido")
        entidad = Entidad(
            pago_id=pago_id,
            importe=importe,
            motivo=motivo,
            clave_idempotencia=uuid4(),
        )
        return self.repositorio.crear(entidad)
