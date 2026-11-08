from sqlalchemy import func
from app.infrastructure.database.models.pago.pago_virtual import PagoVirtualModel
from app.domain.entities.pago.reembolso import Reembolso as Entidad
from app.domain.ports.pago.reembolso_solicitud_repository import ReembolsoRepository as Repositorio
from app.infrastructure.database.models.pago.reembolso import ReembolsoModel as Modelo

def conversionModeloEntidad(modelo: Modelo) -> Entidad:
    return Entidad(
        pago_id=modelo.pago_id,
        importe=modelo.importe,
        motivo=modelo.motivo,
        estado_solicitud=modelo.estado_solicitud,
        revisado_por_id=modelo.revisado_por_id,
        observacion_revision=modelo.observacion_revision,
        clave_idempotencia=modelo.clave_idempotencia,
        mercadopago_refund_id=modelo.mercadopago_refund_id,
        status_mp=modelo.status_mp,
        creado_en=modelo.creado_en,
        revisado_en=modelo.revisado_en,
        creado_en_mp=modelo.creado_en_mp,
        actualizado_en=modelo.actualizado_en,
        id=modelo.id,
    )

def conversionClaseModelo(clase: Entidad) -> Modelo:
    valores = {
        "pago_id": clase.pago_id,
        "importe": clase.importe,
        "motivo": clase.motivo,
        "estado_solicitud": clase.estado_solicitud,
        "revisado_por_id": clase.revisado_por_id,
        "observacion_revision": clase.observacion_revision,
        "clave_idempotencia": clase.clave_idempotencia,
        "mercadopago_refund_id": clase.mercadopago_refund_id,
        "status_mp": clase.status_mp,
        "creado_en": clase.creado_en,
        "revisado_en": clase.revisado_en,
        "creado_en_mp": clase.creado_en_mp,
        "actualizado_en": clase.actualizado_en,
    }
    # Omitir fechas automaticas para que actue server_default.
    return Modelo(**{campo: valor for campo, valor in valores.items() if valor is not None})

class PostgresRepository(Repositorio):
    def __init__(self, db):
        self.db = db

    def crear(self, entidad: Entidad) -> Entidad:
        #se busca que el pago este aprobado:
        pago = self.db.query(PagoVirtualModel).filter(PagoVirtualModel.id == entidad.pago_id).with_for_update().first()
        if pago is None or pago.status != "approved":
            raise ValueError("Se requiere un pago aprobado")
        #Suma todos los reembolsos pendientes de un pago
        #func.sum(Modelo.importe) suma la columna importe de los reembolsos seleccionados
        #func.coalesces(...,0) si la suma devuelve null porque no hay registros, devuelve 0
        #modelo.pago_id == pago.id selecciona unicamente los reembolsos de ese pago
        #scalar() ejecuta la consulta y devuelve un unico valor: el total
        #ese valor se guarda en pendientes
        pendientes = self.db.query(func.coalesce(func.sum(Modelo.importe), 0)).filter(
            Modelo.pago_id == pago.id,
            Modelo.estado_solicitud.in_(["solicitado", "aceptado", "procesando", "requiere_revision"]),
        ).scalar()
        #se verifica que el importe del reembolso no supere al del pago
        if entidad.importe > pago.importe - pago.importe_reembolsado - pendientes:
            raise ValueError("El importe supera el saldo reembolsable")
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
        return [conversionModeloEntidad(m) for m in consulta.order_by(Modelo.creado_en.desc(), Modelo.id.desc()).offset(desplazamiento).limit(limite).all()]

    def actualizar(self, entidad: Entidad, id: int) -> Entidad | None:
        modelo = self.db.query(Modelo).filter(Modelo.id == id).with_for_update().first()
        if modelo is None:
            return None
        modelo.estado_solicitud = entidad.estado_solicitud
        modelo.revisado_por_id = entidad.revisado_por_id
        modelo.observacion_revision = entidad.observacion_revision
        modelo.revisado_en = entidad.revisado_en
        modelo.mercadopago_refund_id = entidad.mercadopago_refund_id
        modelo.status_mp = entidad.status_mp
        modelo.creado_en_mp = entidad.creado_en_mp

        try:
            self.db.commit()
            self.db.refresh(modelo)
        except Exception:
            self.db.rollback()
            raise
        return conversionModeloEntidad(modelo)
