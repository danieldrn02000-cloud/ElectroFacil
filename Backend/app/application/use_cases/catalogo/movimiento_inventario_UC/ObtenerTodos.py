from app.domain.ports.catalogo.movimiento_inventario_repository import MovimientoInventarioRepository as Repository
from app.domain.entities.catalogo.movimiento_inventario import MovimientoInventario as Entidad
from datetime import datetime, date, timezone
from decimal import Decimal
from uuid import UUID, uuid4

class ObtenerTodos:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, limite: int = 100, desplazamiento: int = 0, filtros: dict | None = None):
        return self.repositorio.obtener_todos(limite, desplazamiento, filtros)
