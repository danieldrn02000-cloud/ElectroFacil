from app.domain.entities.catalogo.item_carrito import ItemCarrito as Entidad
from app.domain.ports.catalogo.item_carrito_repository import ItemCarritoRepository as Repository

class Actualizar:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, id: int, cambios: dict) -> Entidad:
        if not cambios:
            raise ValueError("Envia al menos un cambio")
        permitidos = ('cantidad', 'activo')
        if any(campo not in permitidos for campo in cambios):
            raise ValueError("Campo no modificable")
        if any(valor is None and campo not in [] for campo, valor in cambios.items()):
            raise ValueError("El campo no admite null")
        actual = self.repositorio.obtener_por_id(id)

        if actual is None:
            raise LookupError("Registro no encontrado")
        datos = vars(actual).copy()
        datos.update(cambios)
        
        if datos['carrito_id'] <= 0 or datos['producto_id'] <= 0 or datos['cantidad'] <= 0:
            raise ValueError('Carrito, producto y cantidad deben ser positivos')
        entidad = Entidad(**datos)
        return self.repositorio.actualizar(entidad, id)
