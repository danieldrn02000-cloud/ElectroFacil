from app.domain.entities.miscelaneos.informes import Informe as Entidad
from app.domain.ports.miscelaneos.informes_repository import InformeRepository as Repositorio
from app.infrastructure.database.models.miscelaneos.informes_model import InformeModel as Modelo

def conversionModeloEntidad(modelo: Modelo) -> Entidad:
    return Entidad(
        tipo=modelo.tipo,
        archivo=modelo.archivo,
        fecha_inicio=modelo.fecha_inicio,
        fecha_final=modelo.fecha_final,
        fecha_creacion=modelo.fecha_creacion,
        id=modelo.id,
    )

def conversionClaseModelo(clase: Entidad) -> Modelo:
    valores = {
        "tipo": clase.tipo,
        "archivo": clase.archivo,
        "fecha_inicio": clase.fecha_inicio,
        "fecha_final": clase.fecha_final,
        "fecha_creacion": clase.fecha_creacion,
    }
    # Omitir fechas automaticas para que actue server_default.
    return Modelo(**{campo: valor for campo, valor in valores.items() if valor is not None})

class PostgresRepository(Repositorio):
    def __init__(self, db):
        self.db = db

    def crear(self, entidad: Entidad) -> Entidad:
        modelo = conversionClaseModelo(entidad)
        try:
            self.db.add(modelo)
            self.db.commit()
            self.db.refresh(modelo)
        except Exception:
            self.db.rollback()
            raise
        return conversionModeloEntidad(modelo)

    def obtener_por_id(self, id: int) -> Entidad | None:
        modelo = self.db.get(Modelo, id)
        return conversionModeloEntidad(modelo) if modelo is not None else None

    def obtener_todos(self, limite=100, desplazamiento=0, filtros=None):
        if not 1 <= limite <= 500 or desplazamiento < 0:
            raise ValueError("Paginacion invalida")
        consulta = self.db.query(Modelo)
        for campo, valor in (filtros or {}).items():
            if campo not in Modelo.__table__.columns.keys():
                raise ValueError("Filtro desconocido")
            consulta = consulta.filter(getattr(Modelo, campo) == valor)
        return [conversionModeloEntidad(m) for m in consulta.order_by(Modelo.id).offset(desplazamiento).limit(limite).all()]
