from app.domain.entities.catalogo.carrito import Carrito as Entidad
from app.domain.ports.catalogo.carrito_repository import CarritoRepository as Repositorio
from app.infrastructure.database.models.catalogo.carrito import CarritoModel as Modelo

def conversionModeloEntidad(modelo: Modelo) -> Entidad:
    entidad = Entidad(
        registro_usuario=modelo.registro_usuario,
        estado=modelo.estado,
        creado_en=modelo.creado_en,
        id=modelo.id,
    )
    entidad.id = modelo.id  # Compatibilidad con la coma en el constructor original.
    return entidad

def conversionClaseModelo(clase: Entidad) -> Modelo:
    valores = {
        "registro_usuario": clase.registro_usuario,
        "estado": clase.estado,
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

    def actualizar(self, entidad: Entidad, id: int) -> Entidad:
        modelo = self.db.get(Modelo, id)
        if modelo is None:
            raise LookupError("Registro no encontrado")
        try:
            modelo.registro_usuario = entidad.registro_usuario
            modelo.estado = entidad.estado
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
            modelo.estado = False
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise
