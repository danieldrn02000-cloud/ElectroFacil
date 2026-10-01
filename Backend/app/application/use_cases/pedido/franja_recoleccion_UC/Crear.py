from app.domain.ports.pedido.franja_recoleccion_repository import FranjaRecoleccionRepository as Repository
from app.domain.entities.pedido.franja_recoleccion import FranjaRecoleccion as Entidad
from datetime import datetime

class Crear():
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(
            self,
            fecha_inicio: datetime
    ) -> Entidad:

        entidad = Entidad(
            inicio = fecha_inicio,
            cupo = 1
        )
        return self.repositorio.crear(entidad)