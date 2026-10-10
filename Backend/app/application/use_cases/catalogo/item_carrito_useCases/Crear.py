from app.domain.entities.catalogo.item_carrito import ItemCarrito as Entidad
from app.domain.ports.catalogo.item_carrito_repository import ItemCarritoRepository as Repository

class Crear:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(
        self,
        carrito_id: int,
        producto_id: int,
        cantidad: int
    ) -> Entidad:
        datos = {
            "carrito_id": carrito_id,
            "producto_id": producto_id,
            "cantidad": cantidad
        }
        if datos['carrito_id'] <= 0 or datos['producto_id'] <= 0 or datos['cantidad'] <= 0:
            raise ValueError('Carrito, producto y cantidad deben ser positivos')
        entidad = Entidad(**datos)
        return self.repositorio.crear(entidad)
