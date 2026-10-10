from app.domain.entities.catalogo.item_carrito import ItemCarrito as Entidad
from app.domain.ports.catalogo.item_carrito_repository import ItemCarritoRepository as Repositorio
from app.infrastructure.database.models.catalogo.carritoItem import ItemCarritoModel as Modelo

def conversionModeloEntidad(modelo: Modelo) -> Entidad:
    entidad = Entidad(
        carrito_id=modelo.carrito_id,
        producto_id=modelo.producto_id,
        cantidad=modelo.cantidad,
        activo=modelo.activo,
        id=modelo.id,
    )
    return entidad

def conversionClaseModelo(clase: Entidad) -> Modelo:
    valores = {
        "carrito_id": clase.carrito_id,
        "producto_id": clase.producto_id,
        "cantidad": clase.cantidad,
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

    def actualizar(self, entidad: Entidad, id: int) -> Entidad:
        modelo = self.db.get(Modelo, id)
        if modelo is None:
            raise LookupError("Registro no encontrado")
        try:
            modelo.carrito_id = entidad.carrito_id
            modelo.producto_id = entidad.producto_id
            modelo.cantidad = entidad.cantidad
            modelo.activo = entidad.activo
            self.db.commit()
            self.db.refresh(modelo)
        except Exception:
            self.db.rollback()
            raise
        return conversionModeloEntidad(modelo)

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
