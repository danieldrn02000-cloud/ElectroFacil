from app.domain.ports.catalogo.item_carrito_repository import ItemCarritoRepository as Repository
from app.domain.entities.catalogo.item_carrito import ItemCarrito as Entidad

class Crear():
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(
            self,
            carrito_id : int,
            producto_id: int,
            cantidad: int
    ) -> Entidad:
        #validaciones:
        if cantidad <= 0:
            raise ValueError("Cantidad invalidad")
        
        entidad = Entidad(
            carrito_id=carrito_id,
            producto_id= producto_id,
            cantidad = cantidad,
            activo = True
        )

        return self.repositorio.crear(entidad)