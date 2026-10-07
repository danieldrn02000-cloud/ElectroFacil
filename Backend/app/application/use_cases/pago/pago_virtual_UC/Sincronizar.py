from app.domain.ports.pago.pago_virtual_repository import PagoVirtualRepository as Repository
from datetime import datetime, timezone
from decimal import Decimal

class Sincronizar:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, id: int, 
                status: str, 
                status_detail: str | None, 
                mercadopago_payment_id: str, 
                importe_reembolsado: Decimal, 
                metodo_pago_id: str | None = None, 
                tipo_pago_id: str | None = None, 
                aprobado_en: datetime | None = None):
        entidad = self.repositorio.obtener_por_id(id)
        if entidad is None:
            return None
        if not status.strip() or not mercadopago_payment_id.strip():
            raise ValueError("Estado e identificador del pago obligatorios")
        if entidad.mercadopago_payment_id not in (None, mercadopago_payment_id):
            raise ValueError("Otro payment_id requiere otro registro de pago")
        if importe_reembolsado < 0 or importe_reembolsado > entidad.importe:
            raise ValueError("Importe reembolsado invalido")
        entidad.status = status
        entidad.status_detail = status_detail
        entidad.mercadopago_payment_id = mercadopago_payment_id
        entidad.importe_reembolsado = importe_reembolsado
        entidad.metodo_pago_id = metodo_pago_id
        entidad.tipo_pago_id = tipo_pago_id
        entidad.aprobado_en = aprobado_en
        return self.repositorio.actualizar(entidad, id)
