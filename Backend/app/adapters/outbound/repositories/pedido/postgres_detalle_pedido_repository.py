from app.domain.entities.pedido.detalle_pedido import DetallePedido as Entidad
from app.domain.ports.pedido.detalle_pedido_repository import DetallePedidoRepository as Repositorio
from app.infrastructure.database.models.pedido.detalle_pedido import DetallePedidoModel as Modelo

def conversionModeloEntidad(modelo: Modelo) -> Entidad:
    entidad = Entidad(
        orden_pedido_id=modelo.orden_pedido_id,
        producto_id=modelo.producto_id,
        cantidad=modelo.cantidad,
        precio_unitario=modelo.precio_unitario,
        nombre_producto=modelo.nombre_producto,
        activo=modelo.activo,
        id=modelo.id,
    )
    return entidad

def conversionClaseModelo(clase: Entidad) -> Modelo:
    valores = {
        "orden_pedido_id": clase.orden_pedido_id,
        "producto_id": clase.producto_id,
        "cantidad": clase.cantidad,
        "precio_unitario": clase.precio_unitario,
        "nombre_producto": clase.nombre_producto,
        "activo": clase.activo,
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

    def eliminar(self, id: int) -> None:
        modelo = self.db.get(Modelo, id)
        if modelo is None:
            raise LookupError("Registro no encontrado")
        try:
            modelo.activo = False
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise


