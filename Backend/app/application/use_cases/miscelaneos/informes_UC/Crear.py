from app.domain.ports.miscelaneos.informes_repository import InformeRepository as Repository
from app.domain.entities.miscelaneos.informes import Informe as Entidad
from datetime import datetime, date, timezone
from decimal import Decimal
from uuid import UUID, uuid4

class Crear:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(
        self,
        tipo: str,
        archivo: str,
        fecha_inicio: date,
        fecha_final: date,
    ) -> Entidad:
        if fecha_final < fecha_inicio or not archivo.strip():
            raise ValueError("Periodo o referencia del archivo invalido")
        entidad = Entidad(
            tipo=tipo,
            archivo=archivo,
            fecha_inicio=fecha_inicio,
            fecha_final=fecha_final,
        )
        return self.repositorio.crear(entidad)
