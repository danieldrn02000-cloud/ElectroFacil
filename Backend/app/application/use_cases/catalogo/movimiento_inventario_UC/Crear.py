from app.domain.ports.catalogo.movimiento_inventario_repository import MovimientoInventarioRepository as Repository
from app.domain.entities.catalogo.movimiento_inventario import MovimientoInventario as Entidad
from datetime import datetime, date, timezone
from decimal import Decimal
from uuid import UUID, uuid4

class Crear:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(
        self,
        producto_id: int,
        tipo: str,
        motivo: str,
        clave_operacion: str,
        delta_fisico: int = 0,
        delta_reservado: int = 0,
        responsable_registro: int | None = None,
        pedido_id: int | None = None,
    ) -> Entidad:
        if delta_fisico == 0 and delta_reservado == 0:
            raise ValueError("El movimiento debe cambiar existencias")
        entidad = Entidad(
            producto_id=producto_id,
            tipo=tipo,
            motivo=motivo,
            clave_operacion=clave_operacion,
            delta_fisico=delta_fisico,
            delta_reservado=delta_reservado,
            responsable_registro=responsable_registro,
            pedido_id=pedido_id,
        )
        return self.repositorio.crear(entidad)
