from app.domain.entities.usuario.usuario import Usuario as Entidad
from app.domain.ports.usuario.usuario_repository import UsuarioRepository as Repositorio
from app.infrastructure.database.models.usuario.usuario import UsuarioModel as Modelo
from app.domain.policies.estado_usuario import suspension_vencida

def conversionModeloEntidad(modelo: Modelo) -> Entidad:
    entidad = Entidad(
        registro=modelo.registro,
        nombre=modelo.nombre,
        apellidos=modelo.apellidos,
        password_hash=modelo.password_hash,
        correo=modelo.correo,
        rol=modelo.rol,
        estado=modelo.estado,
        creado_en=modelo.creado_en,
        suspendido_hasta=modelo.suspendido_hasta,
    )
    return entidad

def conversionClaseModelo(clase: Entidad) -> Modelo:
    valores = {
        "registro": clase.registro,
        "nombre": clase.nombre,
        "apellidos": clase.apellidos,
        "password_hash": clase.password_hash,
        "correo": clase.correo,
        "rol": clase.rol,
        "estado": clase.estado,
        "creado_en": clase.creado_en,
        "suspendido_hasta": clase.suspendido_hasta,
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

    def obtener_por_registro(self, registro: int) -> Entidad | None:
        modelo = self.db.get(Modelo, registro)
        return conversionModeloEntidad(modelo) if modelo is not None else None

    def obtener_todos(self, limite=100, desplazamiento=0, filtros=None):
        if not 1 <= limite <= 500 or desplazamiento < 0:
            raise ValueError("Paginacion invalida")
        consulta = self.db.query(Modelo)
        for campo, valor in (filtros or {}).items():
            if campo not in Modelo.__table__.columns.keys():
                raise ValueError("Filtro desconocido: " + campo)
            consulta = consulta.filter(getattr(Modelo, campo) == valor)
        return [conversionModeloEntidad(m) for m in consulta.order_by(Modelo.registro).offset(desplazamiento).limit(limite).all()]

    def actualizar(self, entidad: Entidad, registro: int) -> Entidad:
        modelo = self.db.query(Modelo).filter_by(registro=registro).populate_existing().with_for_update().one_or_none()
        if modelo is None:
            raise LookupError("Registro no encontrado")
        try:
            modelo.nombre = entidad.nombre
            modelo.apellidos = entidad.apellidos
            modelo.password_hash = entidad.password_hash
            modelo.correo = entidad.correo
            modelo.rol = entidad.rol
            # Los estados y fechas se modifican únicamente mediante la moderación transaccional.
            self.db.commit()
            self.db.refresh(modelo)
        except Exception:
            self.db.rollback()
            raise
        return conversionModeloEntidad(modelo)

    def eliminar(self, registro: int) -> None:
        modelo = self.db.get(Modelo, registro)
        if modelo is None:
            raise LookupError("Registro no encontrado")
        try:
            modelo.estado = "baja"
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

    # La comprobación se repite bajo bloqueo para no anular una sanción concurrente más reciente.
    def habilitar_suspension_vencida(self, registro, hoy):
        try:
            modelo = self.db.query(Modelo).filter_by(registro=registro).populate_existing().with_for_update().one_or_none()
            if modelo and suspension_vencida(modelo, hoy):
                modelo.estado, modelo.suspendido_hasta = "activo", None
            self.db.commit()
            return conversionModeloEntidad(modelo) if modelo else None
        except Exception:
            self.db.rollback()
            raise
