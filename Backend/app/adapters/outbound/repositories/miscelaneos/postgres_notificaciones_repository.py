from app.domain.entities.miscelaneos.notificaciones import Notificacion as Entidad
from app.domain.ports.miscelaneos.notificaciones_repository import NotificacionRepository as Repositorio
from app.infrastructure.database.models.miscelaneos.notificaciones_model import NotificacionModel as Modelo

def conversionModeloEntidad(modelo: Modelo) -> Entidad:
    return Entidad(
        usuario_registro=modelo.usuario_registro,
        tipo=modelo.tipo,
        destinatario=modelo.destinatario,
        clave_evento=modelo.clave_evento,
        estado=modelo.estado,
        intentos=modelo.intentos,
        creado_en=modelo.creado_en,
        ultimo_intento_en=modelo.ultimo_intento_en,
        enviado_en=modelo.enviado_en,
        error=modelo.error,
        id=modelo.id,
    )

def conversionClaseModelo(clase: Entidad) -> Modelo:
    valores = {
        "usuario_registro": clase.usuario_registro,
        "tipo": clase.tipo,
        "destinatario": clase.destinatario,
        "clave_evento": clase.clave_evento,
        "estado": clase.estado,
        "intentos": clase.intentos,
        "creado_en": clase.creado_en,
        "ultimo_intento_en": clase.ultimo_intento_en,
        "enviado_en": clase.enviado_en,
        "error": clase.error,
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
        modelo.estado = entidad.estado
        modelo.intentos = entidad.intentos
        modelo.ultimo_intento_en = entidad.ultimo_intento_en
        modelo.enviado_en = entidad.enviado_en
        modelo.error = entidad.error
        try:
            self.db.commit()
            self.db.refresh(modelo)
        except Exception:
            self.db.rollback()
            raise
        return conversionModeloEntidad(modelo)
