from app.domain.entities.pedido.detalle_pedido import DetallePedido as Entidad
from app.domain.ports.pedido.detalle_pedido_repository import DetallePedidoRepository as Repository
from decimal import Decimal

class Crear:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(
        self,
        orden_pedido_id: int,
        producto_id: int,
        cantidad: int,
        precio_unitario: Decimal,
        nombre_producto: str,
        activo: bool = True,
    ) -> Entidad:
        datos = {
            "orden_pedido_id": orden_pedido_id,
            "producto_id": producto_id,
            "cantidad": cantidad,
            "precio_unitario": precio_unitario,
            "nombre_producto": nombre_producto,
            "activo": activo,
        }
        if datos['orden_pedido_id'] <= 0 or datos['producto_id'] <= 0 or datos['cantidad'] <= 0:
            raise ValueError('Pedido, producto y cantidad deben ser positivos')
        if datos['precio_unitario'] < 0 or not datos['precio_unitario'].is_finite() or not datos['nombre_producto'].strip():
            raise ValueError('Precio o nombre del producto invalidos')
        entidad = Entidad(**datos)
        return self.repositorio.crear(entidad)
