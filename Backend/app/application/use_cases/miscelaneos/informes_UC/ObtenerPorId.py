from app.domain.ports.miscelaneos.informes_repository import InformeRepository as Repository
from app.domain.entities.miscelaneos.informes import Informe as Entidad
from datetime import datetime, date, timezone
from decimal import Decimal
from uuid import UUID, uuid4

class ObtenerPorId:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, id: int):
        return self.repositorio.obtener_por_id(id)
