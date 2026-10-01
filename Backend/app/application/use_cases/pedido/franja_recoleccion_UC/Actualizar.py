from app.domain.ports.pedido.franja_recoleccion_repository import FranjaRecoleccionRepository as Repository
from app.domain.entities.pedido.franja_recoleccion import FranjaRecoleccion as Entidad

class Actualizar():
    def __init__(self, repositorio: Repository, id :int):
        self.repositorio = repositorio
        self.id = id

    def ejecutar(
            self,
            cantidad: int
    ) -> Entidad:
        #se busca que la clave no sea la misma, asi no se repite una accion
        if cantidad <-1 or cantidad >1:
            raise ValueError("EL movimiento debe ser +1 o -1" )

        #se calcula ahora el nuevo cupo:
        actual = self.repositorio.obtener_por_id(self.id)
        cantidad = cantidad + actual.cupo

        if cantidad >=5:
            raise ValueError("La franja ya esta ocupada, vuelve a intentarlo más tarde")
        
        entidad = Entidad(
            cupo = cantidad
        )

        return self.repositorio.actualizar(entidad, self.id)