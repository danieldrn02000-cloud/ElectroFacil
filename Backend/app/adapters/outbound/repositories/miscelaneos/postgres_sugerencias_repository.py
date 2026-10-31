from datetime import datetime

from app.domain.entities.miscelaneos.sugerencias import Sugerencia
from app.domain.ports.miscelaneos.sugerencias_repository import SugerenciaRepository
from app.infrastructure.database.models.miscelaneos.sugerencia_model import SugerenciaModel


# Conversión explícita: la respuesta contiene únicamente los tres campos del módulo.
def conversionModeloEntidad(modelo: SugerenciaModel) -> Sugerencia:
    return Sugerencia(id=modelo.id, opinion=modelo.opinion, fecha=modelo.fecha)


class PostgresRepository(SugerenciaRepository):
    def __init__(self, db):
        self.db = db

    def crear(self, sugerencia: Sugerencia) -> Sugerencia:
        # La fecha procede del caso de uso y el ID de PostgreSQL, nunca del navegador.
        modelo = SugerenciaModel(opinion=sugerencia.opinion, fecha=sugerencia.fecha)
        try:
            self.db.add(modelo)
            self.db.flush()
            resultado = conversionModeloEntidad(modelo)
            self.db.commit()
            return resultado
        except Exception:
            self.db.rollback()
            raise

    def obtener_todos(self, limite: int, desplazamiento: int,
                      desde: datetime | None = None,
                      hasta: datetime | None = None) -> list[Sugerencia]:
        consulta = self.db.query(SugerenciaModel)
        if desde is not None:
            consulta = consulta.filter(SugerenciaModel.fecha >= desde)
        if hasta is not None:
            consulta = consulta.filter(SugerenciaModel.fecha < hasta)
        filas = (consulta.order_by(SugerenciaModel.fecha.desc(), SugerenciaModel.id.desc())
                 .offset(desplazamiento).limit(limite).all())
        return [conversionModeloEntidad(fila) for fila in filas]
