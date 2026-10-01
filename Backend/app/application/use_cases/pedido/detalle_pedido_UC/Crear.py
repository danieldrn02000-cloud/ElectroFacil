from app.domain.ports.pedido.detalle_pedido_repository import DetallePedidoRepository as Repository
from app.domain.entities.pedido.detalle_pedido import DetallePedido as Entidad

from decimal import Decimal
class Crear():
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(
            self,
            orden_pedido_id: int,
            producto_id: int,
            cantidad: int,
            precio_unitario: Decimal,
            nombre_producto: str
    ) -> Entidad:
        if cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor a cero.")

        if precio_unitario <= 0:
            raise ValueError("El precio unitario debe ser mayor a cero.")

        if nombre_producto.strip() == "":
            raise ValueError("El nombre del producto no puede estar vacío.")
                    
        entidad = Entidad(
            orden_pedido_id= orden_pedido_id,
            producto_id= producto_id,
            cantidad= cantidad,
            precio_unitario= precio_unitario,
            nombre_producto= nombre_producto
        )

        return self.repositorio.crear(entidad)