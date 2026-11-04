from app.domain.entities.usuario.sesiones_usuarios import SesionUsuario as Entidad
from app.domain.ports.usuario.sesiones_usuarios_repository import SesionUsuarioRepository as Repositorio
from app.infrastructure.database.models.usuario.sesiones_usuarios_model import SesionUsuarioModel as Modelo
from app.infrastructure.database.models.usuario.usuario import UsuarioModel
from app.domain.policies.estado_usuario import AccesoUsuarioDenegado
from datetime import datetime, timezone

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
            # Serializar login y moderación impide emitir una sesión después de la revocación.
            usuario = self.db.query(UsuarioModel).filter_by(registro=entidad.usuario_registro).populate_existing().with_for_update().one_or_none()
            if not usuario or usuario.estado != "activo":
                raise AccesoUsuarioDenegado("Inicio de sesión denegado")
            
            self.db.add(modelo)
            self.db.commit()
            self.db.refresh(modelo)
        except Exception:
            self.db.rollback()
            raise
        return conversionModeloEntidad(modelo)

    def obtener_por_id(self, id: int) -> Entidad | None:
        modelo = self.db.query(Modelo).filter(Modelo.id == id).populate_existing().with_for_update().first()
        return conversionModeloEntidad(modelo) if modelo is not None else None

    def obtener_todos(self, limite=100, desplazamiento=0, filtros=None):
        if not 1 <= limite <= 500 or desplazamiento < 0:
            raise ValueError("Paginacion invalida")
        
        consulta = self.db.query(Modelo).populate_existing() #populate_existing() para evitar errores de sesión en transacciones concurrentes
        for campo, valor in (filtros or {}).items():
            if campo not in Modelo.__table__.columns.keys():
                raise ValueError("Filtro desconocido")
            consulta = consulta.filter(getattr(Modelo, campo) == valor)
            
        return [conversionModeloEntidad(m) for m in consulta.order_by(Modelo.id).offset(desplazamiento).limit(limite).all()]

    def actualizar(self, entidad: Entidad, id: int) -> Entidad | None:
        try:
            modelo = self.db.query(Modelo).filter(Modelo.id == id).populate_existing().with_for_update().first()
            if modelo is None:
                return None
            if entidad.revocado_en is None and (modelo.revocado_en is not None or datetime.now(timezone.utc) >= modelo.expira_en):
                raise ValueError("La sesión ya no es válida.")
            modelo.ultima_actividad_en = entidad.ultima_actividad_en
            modelo.expira_en = entidad.expira_en
            # Una actualización de actividad nunca borra la revocación de otra transacción.
            if entidad.revocado_en is not None:
                modelo.revocado_en = modelo.revocado_en or entidad.revocado_en
            self.db.commit()
            self.db.refresh(modelo)
        except Exception:
            self.db.rollback()
            raise
        return conversionModeloEntidad(modelo)
