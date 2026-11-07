from app.domain.entities.catalogo.producto import Producto as Entidad
from app.domain.ports.catalogo.producto_repository import ProductoRepository as Repositorio
from app.infrastructure.database.models.catalogo.producto import ProductoModel as Modelo
from app.infrastructure.database.models.catalogo.categoria import CategoriaModel

def conversionModeloEntidad(modelo: Modelo) -> Entidad:
    entidad = Entidad(
        id=modelo.id,
        nombre=modelo.nombre,
        descripcion=modelo.descripcion,
        precio=modelo.precio,
        stock_fisico=modelo.stock_fisico,
        stock_referencia=modelo.stock_referencia,
        stock_reservado=modelo.stock_reservado,
        stock_disponible=modelo.stock_disponible,
        imagen_url=modelo.imagen_url,
        doc_tecnico_url=modelo.doc_tecnico_url,
        activo=modelo.activo,
        categoria_id=modelo.categoria_id,
        porcentaje_escasez=modelo.porcentaje_escasez,
        valor=modelo.valor,
        estado=modelo.estado,
    )
    return entidad

def conversionClaseModelo(clase: Entidad) -> Modelo:
    valores = {
        "nombre": clase.nombre,
        "descripcion": clase.descripcion,
        "precio": clase.precio,
        "stock_fisico": clase.stock_fisico,
        "stock_referencia": clase.stock_referencia,
        "stock_reservado": clase.stock_reservado,
        "stock_disponible": clase.stock_disponible,
        "imagen_url": clase.imagen_url,
        "doc_tecnico_url": clase.doc_tecnico_url,
        "activo": clase.activo,
        "categoria_id": clase.categoria_id,
        "porcentaje_escasez": clase.porcentaje_escasez,
        "valor": clase.valor,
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

    # Bloquear la fila permite reemplazos simultáneos sin dejar imágenes intermedias.
    def actualizar_imagen(self, id: int, referencia: str) -> tuple[Entidad, str | None]:
        try:
            modelo = (self.db.query(Modelo).filter(Modelo.id == id).populate_existing().with_for_update().one_or_none())
            if modelo is None:
                raise LookupError("Producto no encontrado")

            anterior = modelo.imagen_url
            modelo.imagen_url = referencia

            self.db.flush()
            entidad = conversionModeloEntidad(modelo)
            self.db.commit()
            return entidad, anterior

        except Exception:
            self.db.rollback()
            raise

    def obtener_por_id(self, id: int) -> Entidad | None:
        modelo = self.db.get(Modelo, id)
        return conversionModeloEntidad(modelo) if modelo is not None else None

    # El cálculo del caso de uso usa stock fresco y conserva este bloqueo hasta commit.
    def obtener_para_actualizar(self, id: int) -> Entidad | None:
        modelo = (self.db.query(Modelo).filter(Modelo.id == id)
                  .populate_existing().with_for_update().one_or_none())
        return conversionModeloEntidad(modelo) if modelo is not None else None

    # Bloqueo y actualización de un solo campo: no sobrescribir otros cambios del producto.
    def actualizar_documento(self, id: int, referencia: str) -> tuple[Entidad, str | None]:
        try:
            modelo = (self.db.query(Modelo).filter(Modelo.id == id)
                      .populate_existing().with_for_update().one_or_none())
            if modelo is None:
                raise LookupError("Producto no encontrado")
            anterior = modelo.doc_tecnico_url
            modelo.doc_tecnico_url = referencia
            self.db.flush()
            entidad = conversionModeloEntidad(modelo)
            self.db.commit()
            return entidad, anterior
        except Exception:
            self.db.rollback()
            raise

    def obtener_todos(self, limite=100, desplazamiento=0, filtros=None):
        if not 1 <= limite <= 500 or desplazamiento < 0:
            raise ValueError("Paginacion invalida")
        # Catálogo visible para todos los roles: producto y categoría deben estar activos.
        consulta = self.db.query(Modelo).join(CategoriaModel, Modelo.categoria_id == CategoriaModel.id).filter(
            Modelo.activo.is_(True), CategoriaModel.activa.is_(True))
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
            modelo.nombre = entidad.nombre
            modelo.valor = entidad.valor
            modelo.descripcion = entidad.descripcion
            modelo.precio = entidad.precio
            modelo.stock_fisico = entidad.stock_fisico
            modelo.stock_referencia = entidad.stock_referencia
            modelo.stock_reservado = entidad.stock_reservado
            modelo.stock_disponible = entidad.stock_disponible
            # La imagen solo cambia en actualizar_imagen; evita sobrescribir una subida concurrente.
            # El PDF solo cambia en actualizar_documento; omitirlo conserva el archivo actual.
            modelo.activo = entidad.activo
            modelo.categoria_id = entidad.categoria_id
            modelo.porcentaje_escasez = entidad.porcentaje_escasez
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
