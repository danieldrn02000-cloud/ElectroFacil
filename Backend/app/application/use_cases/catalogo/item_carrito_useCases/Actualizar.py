from app.domain.ports.catalogo.item_carrito_repository import ItemCarritoRepository as Repository
from app.domain.entities.catalogo.item_carrito import ItemCarrito as Entidad

class Actualizar():
    def __init__(self, repositorio: Repository, id:int):
        self.repositorio = repositorio
        self.id = id

    def ejecutar(
            self,
            cantidad: int
    ) -> Entidad:
        #validaciones:
        if cantidad <= 0:
            raise ValueError("Cantidad invalidad")
        
        entidad = Entidad(
            carrito_id=None,
            producto_id= None,
            cantidad = cantidad,
            activo = True
        )

        return self.repositorio.actualizar(entidad, self.id)