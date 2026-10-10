from app.domain.entities.pedido.historial_pedido import HistorialPedido as Entidad
from app.domain.ports.pedido.historial_pedido_repository import HistorialPedidoRepository as Repositorio
from app.infrastructure.database.models.pedido.historial_pedido import HistorialPedidoModel as Modelo

def conversionModeloEntidad(modelo: Modelo) -> Entidad:
    entidad = Entidad(
        orden_pedido_id=modelo.orden_pedido_id,
        tipo_evento=modelo.tipo_evento,
        clave_evento=modelo.clave_evento,
        usuario_id=modelo.usuario_id,
        creado_en=modelo.creado_en,
        id=modelo.id,
    )
    return entidad

def conversionClaseModelo(clase: Entidad) -> Modelo:
    valores = {
        "orden_pedido_id": clase.orden_pedido_id,
        "tipo_evento": clase.tipo_evento,
        "clave_evento": clase.clave_evento,
        "usuario_id": clase.usuario_id,
        "creado_en": clase.creado_en,
    }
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
                raise ValueError("Filtro desconocido: " + campo)
            consulta = consulta.filter(getattr(Modelo, campo) == valor)
        return [conversionModeloEntidad(m) for m in consulta.order_by(Modelo.id).offset(desplazamiento).limit(limite).all()]
