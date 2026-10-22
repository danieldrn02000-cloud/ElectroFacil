from app.domain.entities.usuario.sesiones_usuarios import SesionUsuario as Entidad
from app.domain.ports.usuario.sesiones_usuarios_repository import SesionUsuarioRepository as Repositorio
from app.infrastructure.database.models.usuario.sesiones_usuarios_model import SesionUsuarioModel as Modelo

def conversionModeloEntidad(modelo: Modelo) -> Entidad:
    return Entidad(
        usuario_registro=modelo.usuario_registro,
        token_hash=modelo.token_hash,
        expira_en=modelo.expira_en,
        tipo_sesion=modelo.tipo_sesion,
        ultima_actividad_en=modelo.ultima_actividad_en,
        creado_en=modelo.creado_en,
        revocado_en=modelo.revocado_en,
        id=modelo.id,
    )

def conversionClaseModelo(clase: Entidad) -> Modelo:
    valores = {
        "usuario_registro": clase.usuario_registro,
        "token_hash": clase.token_hash,
        "expira_en": clase.expira_en,
        "tipo_sesion": clase.tipo_sesion,
        "ultima_actividad_en": clase.ultima_actividad_en,
        "creado_en": clase.creado_en,
        "revocado_en": clase.revocado_en,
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
        modelo = self.db.query(Modelo).filter(Modelo.id == id).with_for_update().first()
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

    def actualizar(self, entidad: Entidad, id: int) -> Entidad | None:
        modelo = self.db.query(Modelo).filter(Modelo.id == id).with_for_update().first()
        if modelo is None:
            return None
        modelo.ultima_actividad_en = entidad.ultima_actividad_en
        modelo.expira_en = entidad.expira_en
        modelo.revocado_en = entidad.revocado_en
        try:
            self.db.commit()
            self.db.refresh(modelo)
        except Exception:
            self.db.rollback()
            raise
        return conversionModeloEntidad(modelo)
