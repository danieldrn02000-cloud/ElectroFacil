from app.domain.entities.catalogo.movimiento_inventario import MovimientoInventario
from app.domain.ports.catalogo.movimiento_inventario_repository import MovimientoInventarioRepository

class RegistrarAbastecimiento:
    def __init__(self, repositorio: MovimientoInventarioRepository):
        self.repositorio = repositorio

    def ejecutar(self, producto_id: int, cantidad: int, motivo: str, clave_operacion: str, responsable_registro: int | None = None):
        if producto_id <= 0 or cantidad <= 0:
            raise ValueError("Producto y cantidad deben ser positivos")
        if not motivo.strip() or not clave_operacion.strip():
            raise ValueError("Motivo y clave de operacion requeridos")
        entidad = MovimientoInventario(
            producto_id=producto_id,
            tipo="abastecimiento",
            delta_fisico=cantidad,
            delta_reservado=0,
            motivo=motivo,
            clave_operacion=clave_operacion,
            responsable_registro=responsable_registro,
        )
        return self.repositorio.crear(entidad)
