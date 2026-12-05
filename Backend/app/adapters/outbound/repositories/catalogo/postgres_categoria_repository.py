from app.domain.entities.catalogo.categoria import Categoria as Entidad
from app.domain.ports.catalogo.categoria_repository import CategoriaRepository as Repositorio
from app.infrastructure.database.models.catalogo.categoria import CategoriaModel as Modelo
from app.infrastructure.database.models.catalogo.producto import ProductoModel
from app.domain.policies.eliminacion_categoria import validar_eliminacion_categoria

def conversionModeloEntidad(modelo: Modelo) -> Entidad:
    entidad = Entidad(
        id=modelo.id,
        nombre=modelo.nombre,
        activa=modelo.activa,
        icono_url=modelo.icono_url,
    )
    return entidad

def conversionClaseModelo(clase: Entidad) -> Modelo:
    valores = {
        "nombre": clase.nombre,
        "activa": clase.activa,
    }
    return Modelo(**{campo: valor for campo, valor in valores.items() if valor is not None})

class PostgresRepository(Repositorio):
    def __init__(self, db):
        self.db = db

    def tiene_productos(self, id: int) -> bool:
        return self.db.query(self.db.query(ProductoModel).filter(ProductoModel.categoria_id == id).exists()).scalar()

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
        consulta = self.db.query(Modelo).filter(Modelo.activa.is_(True))
        for campo, valor in (filtros or {}).items():
            if campo not in Modelo.__table__.columns.keys():
                raise ValueError("Filtro desconocido: " + campo)
            consulta = consulta.filter(getattr(Modelo, campo) == valor)
        return [conversionModeloEntidad(m) for m in consulta.order_by(Modelo.id).offset(desplazamiento).limit(limite).all()]

    def actualizar(self, entidad: Entidad, id: int, *, campos: tuple[str, ...]) -> Entidad:
        modelo = self.db.get(Modelo, id)
        if modelo is None:
            raise LookupError("Registro no encontrado")
        try:
            for campo in campos:
                setattr(modelo, campo, getattr(entidad, campo))
            self.db.commit()
            self.db.refresh(modelo)
        except Exception:
            self.db.rollback()
            raise
        return conversionModeloEntidad(modelo)

    def eliminar(self, id: int) -> None:
        try:
            # Repetir la comprobación bajo bloqueo antes de confirmar la baja.
            modelo = (self.db.query(Modelo).filter(Modelo.id == id)
                      .populate_existing().with_for_update().one_or_none())
            if modelo is None:
                raise LookupError("Categoría no encontrada")
            validar_eliminacion_categoria(self.tiene_productos(id))
            modelo.activa = False
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

    # Escritura específica y bloqueo para no sobrescribir cambios simultáneos del catálogo.
    def actualizar_icono(self, id: int, referencia: str) -> tuple[Entidad, str | None]:
        try:
            modelo = (self.db.query(Modelo).filter(Modelo.id == id)
                      .populate_existing().with_for_update().one_or_none())
            if modelo is None:
                raise LookupError("Categoría no encontrada")
            anterior = modelo.icono_url
            modelo.icono_url = referencia
            self.db.flush()
            entidad = conversionModeloEntidad(modelo)
            self.db.commit()
            return entidad, anterior
        except Exception:
            self.db.rollback()
            raise
