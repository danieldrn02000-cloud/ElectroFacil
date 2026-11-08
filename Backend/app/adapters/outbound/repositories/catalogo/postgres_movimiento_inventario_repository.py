from app.infrastructure.database.models.catalogo.producto import ProductoModel
from app.domain.entities.catalogo.movimiento_inventario import MovimientoInventario as Entidad
from app.domain.ports.catalogo.movimiento_inventario_repository import MovimientoInventarioRepository as Repositorio
from app.infrastructure.database.models.catalogo.movimiento_inventario_model import MovimientoInventarioModel as Modelo

def conversionModeloEntidad(modelo: Modelo) -> Entidad:
    return Entidad(
        producto_id=modelo.producto_id,
        tipo=modelo.tipo,
        delta_fisico=modelo.delta_fisico,
        delta_reservado=modelo.delta_reservado,
        motivo=modelo.motivo,
        clave_operacion=modelo.clave_operacion,
        responsable_registro=modelo.responsable_registro,
        pedido_id=modelo.pedido_id,
        creado_en=modelo.creado_en,
        id=modelo.id,
    )

def conversionClaseModelo(clase: Entidad) -> Modelo:
    valores = {
        "producto_id": clase.producto_id,
        "tipo": clase.tipo,
        "delta_fisico": clase.delta_fisico,
        "delta_reservado": clase.delta_reservado,
        "motivo": clase.motivo,
        "clave_operacion": clase.clave_operacion,
        "responsable_registro": clase.responsable_registro,
        "pedido_id": clase.pedido_id,
        "creado_en": clase.creado_en,
    }
    # Omitir fechas automaticas para que actue server_default.
    return Modelo(**{campo: valor for campo, valor in valores.items() if valor is not None})

class PostgresRepository(Repositorio):
    def __init__(self, db):
        self.db = db

    def crear(self, entidad: Entidad) -> Entidad:
        #validaciones:
        producto = self.db.query(ProductoModel).filter(ProductoModel.id == entidad.producto_id).with_for_update().first()
        if producto is None:
            raise ValueError("Producto no encontrado")
        repetido = self.db.query(Modelo).filter(Modelo.clave_operacion == entidad.clave_operacion).first()
        if repetido is not None:
            if any(getattr(repetido, campo) != getattr(entidad, campo) for campo in ("producto_id", "pedido_id", "tipo", "delta_fisico", "delta_reservado", "motivo", "responsable_registro")):
                raise ValueError("La clave ya identifica un movimiento diferente")
            return conversionModeloEntidad(repetido)
        fisico = producto.stock_fisico + entidad.delta_fisico
        reservado = producto.stock_reservado + entidad.delta_reservado
        if fisico < 0 or reservado < 0 or reservado > fisico:
            raise ValueError("El movimiento deja existencias invalidas")
        producto.stock_fisico = fisico
        producto.stock_reservado = reservado
        producto.stock_disponible = fisico - reservado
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
        return [conversionModeloEntidad(m) for m in consulta.order_by(Modelo.creado_en.desc(), Modelo.id.desc()).offset(desplazamiento).limit(limite).all()]
