from app.domain.ports.catalogo.movimiento_inventario_repository import MovimientoInventarioRepository as Repository
from app.domain.entities.catalogo.movimiento_inventario import MovimientoInventario as Entidad
from datetime import datetime, date, timezone
from decimal import Decimal
from uuid import UUID, uuid4

class ObtenerPorId:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, id: int):
        return self.repositorio.obtener_por_id(id)
