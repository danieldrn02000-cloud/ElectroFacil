from datetime import datetime
from zoneinfo import ZoneInfo
from app.infrastructure.database.models.catalogo.franja_recolecion import FranjaRecoleccionModel
from app.domain.entities.pedido.orden_pedido import OrdenPedido as Entidad
from app.domain.ports.pedido.orden_pedido_repository import OrdenPedidoRepository as Repositorio
from app.infrastructure.database.models.pedido.orden_pedido import OrdenPedidoModel as Modelo

def conversionModeloEntidad(modelo: Modelo) -> Entidad:
    entidad = Entidad(
        registro_usuario=modelo.registro_usuario,
        franja_id=modelo.franja_id,
        metodo_pago=modelo.metodo_pago,
        total=modelo.total,
        clave_idempotencia=modelo.clave_idempotencia,
        estado_pedido=modelo.estado_pedido,
        estado_pago=modelo.estado_pago,
        creado_en=modelo.creado_en,
        listo_en=modelo.listo_en,
        limite_retiro=modelo.limite_retiro,
        limite_prorroga=modelo.limite_prorroga,
        entregado_en=modelo.entregado_en,
        cancelado_en=modelo.cancelado_en,
        motivo_cancelacion=modelo.motivo_cancelacion,
        id=modelo.id,
    )
    return entidad

def conversionClaseModelo(clase: Entidad) -> Modelo:
    valores = {
        "registro_usuario": clase.registro_usuario,
        "franja_id": clase.franja_id,
        "metodo_pago": clase.metodo_pago,
        "total": clase.total,
        "clave_idempotencia": clase.clave_idempotencia,
        "estado_pedido": clase.estado_pedido,
        "estado_pago": clase.estado_pago,
        "creado_en": clase.creado_en,
        "listo_en": clase.listo_en,
        "limite_retiro": clase.limite_retiro,
        "limite_prorroga": clase.limite_prorroga,
        "entregado_en": clase.entregado_en,
        "cancelado_en": clase.cancelado_en,
        "motivo_cancelacion": clase.motivo_cancelacion,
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
            if entidad.estado_pedido == "listo" and modelo.estado_pedido != "listo":
                franja = self.db.get(FranjaRecoleccionModel, modelo.franja_id)
                if franja is None:
                    raise ValueError("Franja no encontrada")
                inicio = franja.inicio
                if inicio.tzinfo is None:
                    inicio = inicio.replace(tzinfo=ZoneInfo("America/Mexico_City"))
                if datetime.now(ZoneInfo("America/Mexico_City")) < inicio:
                    raise ValueError("Todavia no llega el horario de la franja")
            modelo.registro_usuario = entidad.registro_usuario
            modelo.franja_id = entidad.franja_id
            modelo.metodo_pago = entidad.metodo_pago
            modelo.total = entidad.total
            modelo.clave_idempotencia = entidad.clave_idempotencia
            modelo.estado_pedido = entidad.estado_pedido
            modelo.estado_pago = entidad.estado_pago
            modelo.listo_en = entidad.listo_en
            modelo.limite_retiro = entidad.limite_retiro
            modelo.limite_prorroga = entidad.limite_prorroga
            modelo.entregado_en = entidad.entregado_en
            modelo.cancelado_en = entidad.cancelado_en
            modelo.motivo_cancelacion = entidad.motivo_cancelacion
            self.db.commit()
            self.db.refresh(modelo)
        except Exception:
            self.db.rollback()
            raise
        return conversionModeloEntidad(modelo)

    def eliminar(self, id: int) -> None:
        raise ValueError("Los pedidos se cancelan con Actualizar y un motivo; no se borran")
