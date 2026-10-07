from app.domain.entities.pago.pago_virtual import PagoVirtual as Entidad
from app.domain.ports.pago.pago_virtual_repository import PagoVirtualRepository as Repositorio
from app.infrastructure.database.models.pago.pago_virtual import PagoVirtualModel as Modelo

def conversionModeloEntidad(modelo: Modelo) -> Entidad:
    return Entidad(
        pedido_id=modelo.pedido_id,
        importe=modelo.importe,
        external_reference=modelo.external_reference,
        mercadopago_payment_id=modelo.mercadopago_payment_id,
        mercadopago_preference_id=modelo.mercadopago_preference_id,
        status=modelo.status,
        status_detail=modelo.status_detail,
        moneda=modelo.moneda,
        importe_reembolsado=modelo.importe_reembolsado,
        metodo_pago_id=modelo.metodo_pago_id,
        tipo_pago_id=modelo.tipo_pago_id,
        creado_en=modelo.creado_en,
        actualizado_en=modelo.actualizado_en,
        aprobado_en=modelo.aprobado_en,
        id=modelo.id,
    )

def conversionClaseModelo(clase: Entidad) -> Modelo:
    valores = {
        "pedido_id": clase.pedido_id,
        "importe": clase.importe,
        "external_reference": clase.external_reference,
        "mercadopago_payment_id": clase.mercadopago_payment_id,
        "mercadopago_preference_id": clase.mercadopago_preference_id,
        "status": clase.status,
        "status_detail": clase.status_detail,
        "moneda": clase.moneda,
        "importe_reembolsado": clase.importe_reembolsado,
        "metodo_pago_id": clase.metodo_pago_id,
        "tipo_pago_id": clase.tipo_pago_id,
        "creado_en": clase.creado_en,
        "actualizado_en": clase.actualizado_en,
        "aprobado_en": clase.aprobado_en,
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

        #aqui se aplican los filtros
        #filtros or {} usa el diccionario recibido o un diccionario vacio si filtros is None
        #.items() devuelve las parejas de claves y valores. Como: "usuario_registro: 1234, "estado":"pendiente"
        for campo, valor in (filtros or {}).items():
            if campo not in Modelo.__table__.columns.keys(): #modelo.table.keys obtieene los nombres de las columnas del modelo
                raise ValueError("Filtro desconocido")
            #getattr() obtiene un atributo usando su nombre como texto. Por ejemplo: getattr(Modelo, "estado") equivale a Modelo.estado
            #Ejemplo: consulta = consulta.filter(getattr(Modelo, "estado") == "pendiente")
            #si coincide se guarda
            consulta = consulta.filter(getattr(Modelo, campo) == valor)
            #aqui se ordena por id y aplicando paginacion 
            #se recorre cada registro de modelo y se convierten a clase, la cual esta se regresa al caso de uso
        return [conversionModeloEntidad(m) for m in consulta.order_by(Modelo.id).offset(desplazamiento).limit(limite).all()]

    def actualizar(self, entidad: Entidad, id: int) -> Entidad | None:
        modelo = self.db.query(Modelo).filter(Modelo.id == id).with_for_update().first()
        if modelo is None:
            return None
        modelo.mercadopago_payment_id = entidad.mercadopago_payment_id
        modelo.mercadopago_preference_id = entidad.mercadopago_preference_id
        modelo.status = entidad.status
        modelo.status_detail = entidad.status_detail
        modelo.importe_reembolsado = entidad.importe_reembolsado
        modelo.metodo_pago_id = entidad.metodo_pago_id
        modelo.tipo_pago_id = entidad.tipo_pago_id
        modelo.aprobado_en = entidad.aprobado_en
        try:
            self.db.commit()
            self.db.refresh(modelo)
        except Exception:
            self.db.rollback()
            raise
        return conversionModeloEntidad(modelo)
