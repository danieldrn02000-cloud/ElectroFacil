from app.domain.entities.pago.evento_pago import EventoPago as Entidad
from app.domain.ports.pago.evento_pago_repository import EventoPagoRepository as Repositorio
from app.infrastructure.database.models.pago.evento_pago import EventoPagoModel as Modelo

def conversionModeloEntidad(modelo: Modelo) -> Entidad:
    return Entidad(
        pago_id=modelo.pago_id,
        accion=modelo.accion,
        status=modelo.status,
        status_detail=modelo.status_detail,
        registrado_en=modelo.registrado_en,
        id=modelo.id,
    )

def conversionClaseModelo(clase: Entidad) -> Modelo:
    valores = {
        "pago_id": clase.pago_id,
        "accion": clase.accion,
        "status": clase.status,
        "status_detail": clase.status_detail,
        "registrado_en": clase.registrado_en,
    }
    #Construye un diccionario sin los valores None
    #campo y valor salen de cada pareja que devuelve valores.items(), por ejemplo "pedido_id": 15
    #**convierte el diccionar en argumentos con nombre, ejemplo: pedido_id = 15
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
        return [conversionModeloEntidad(m) for m in consulta.order_by(Modelo.registrado_en.desc(), Modelo.id.desc()).offset(desplazamiento).limit(limite).all()]
