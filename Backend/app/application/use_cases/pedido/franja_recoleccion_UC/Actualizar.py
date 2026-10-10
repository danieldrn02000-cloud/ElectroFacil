from app.domain.entities.pedido.franja_recoleccion import FranjaRecoleccion as Entidad
from app.domain.ports.pedido.franja_recoleccion_repository import FranjaRecoleccionRepository as Repository
from datetime import datetime
from zoneinfo import ZoneInfo

class Actualizar:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, id: int, cambios: dict) -> Entidad:
        if not cambios:
            raise ValueError("Envia al menos un cambio")
        permitidos = ( 'cupo')

        if any(campo not in permitidos for campo in cambios):
            raise ValueError("Campo no modificable")
        if any(valor is None and campo not in [] for campo, valor in cambios.items()):
            raise ValueError("El campo no admite null")

        if  cambios['cupo'] <-1 or cambios['cupo'] > 1:
            raise ValueError("solamente se puede agregar un cupo a la vez")

        

        actual = self.repositorio.obtener_por_id(id)
        if actual is None:
            raise LookupError("Registro no encontrado")
        
        datos = vars(actual).copy()
        suma = cambios['cupo'] + datos['cupo']
        cambios['cupo'] = suma
        datos.update(cambios)

        if not 0 <= datos['cupo'] <= 5:
            raise ValueError('El cupo ocupado debe estar entre cero y cinco')

        entidad = Entidad(**datos)
        return self.repositorio.actualizar(entidad, id)
