from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from app.domain.ports.pedido.orden_pedido_repository import OrdenPedidoRepository as Repository
from app.domain.entities.pedido.orden_pedido import OrdenPedido as Entidad

class Actualizar():
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(
            self,
            id: int,
            cambios: dict
    ) -> Entidad:


        #se busca que la clave no sea la misma, asi no se repite una accion
        if not cambios:
            raise ValueError("Debes enviar al menos un campo")

        actual = self.repositorio.obtener_por_id(id)

        if actual is None:
            raise LookupError("El producto no existe o esta inactivo")

        #obtenemos valores que estan guardados
        datos = {
            "registro_usuario" : actual.registro_usuario,
            "franja_id" : actual.franja_id,
            "metodo_pago" : actual.metodo_pago,
            "total" : actual.total,
            "estado_pedido" : actual.estado_pedido,
            "estado_pago": actual.estado_pago,
            "clave_idempotencia": actual.clave_idempotencia,
            "motivo_cancelacion": actual.motivo_cancelacion,
            "listo_en": actual.listo_en,
            "limite_retiro": actual.limite_retiro,
            "limite_prorroga": actual.limite_prorroga,
            "entregado_en": actual.entregado_en,
            "cancelado_en": actual.cancelado_en
        }

        datos.update(cambios)

        #validaciones
        if datos["estado_pedido"] not in ["pendiente", "listo", "prorroga", "finalizado", "cancelado"]:
            raise ValueError("El estado del pedido no es valido")

        if datos["estado_pago"] not in ["pendiente", "rechazado", "finalizado", "reembolso", "reembolso pendiente"]:
            raise ValueError("El estado del pago no es valido")

        if datos["clave_idempotencia"] is None or datos["clave_idempotencia"] == "" or datos["clave_idempotencia"] == actual.clave_idempotencia:
            raise ValueError("La clave de idempotencia no puede ser nula o vacia, tambien no puede ser la misma que la anterior")

        if datos["estado_pedido"] == "finalizado" and datos["estado_pago"] == "pendiente":
            raise ValueError("El pedido no puede finalizarse si el pago esta pendiente")

        if datos["estado_pedido"] == actual.estado_pedido and datos["estado_pago"] == actual.estado_pago:
            raise ValueError("No se puede actualizar el pedido con los mismos valores")
            
        if datos["estado_pedido"] == "finalizado" and actual.estado_pedido == "pendiente" or actual.estado_pedido == "cancelado":
            raise ValueError("No se puede finalizar el pedido si aun no esta listo para entregarse o si esta cancelado")

        #logica de negocio para actualizar los campos de la entidad
        if datos["estado_pedido"] == "listo":
            actual.listo_en = datetime.now(ZoneInfo("America/Mexico_City")).replace(second=0, microsecond=0)
            actual.limite_retiro = sumar_un_dia_habil(actual.listo_en)
            actual.limite_prorroga = sumar_un_dia_habil(actual.limite_retiro)
        
        if datos["estado_pedido"] == "finalizado":
            actual.entregado_en = datetime.now(ZoneInfo("America/Mexico_City")).replace(second=0, microsecond=0)

#CANCELACION DE PEDIDO
#Se corrobora que el pedido no haya finalizado y que si se pago se cambie el estado del pedido a "en espera de reembolso" y se guarde la fecha de cancelacion
        if datos["estado_pedido"] == "cancelado":
            if datos["motivo_cancelacion"] is None or datos["motivo_cancelacion"] == "":
                raise ValueError("Debes proporcionar un motivo de cancelación")
            if actual.estado_pedido == "finalizado":
                raise ValueError("No se puede cancelar un pedido que ya ha sido finalizado")
            if datos["estado_pago"] == "finalizado":
                datos["estado_pago"] = "reembolso pendiente"
            
            actual.cancelado_en = datetime.now(ZoneInfo("America/Mexico_City")).replace(second=0, microsecond=0)

        entidad = Entidad(
            registro_usuario = actual.registro_usuario,
            franja_id = actual.franja_id,
            metodo_pago = actual.metodo_pago,
            total = actual.total,
            estado_pedido = datos["estado_pedido"],
            estado_pago = datos["estado_pago"],
            clave_idempotencia = datos["clave_idempotencia"],
            listo_en = actual.listo_en,
            limite_retiro = actual.limite_retiro,
            limite_prorroga = actual.limite_prorroga,
            entregado_en = actual.entregado_en,
            motivo_cancelacion = datos["motivo_cancelacion"],
            cancelado_en = actual.cancelado_en
        )

        return self.repositorio.actualizar(entidad, id)

def sumar_un_dia_habil(fecha: datetime) -> datetime:
    fecha += timedelta(days=1)
    while fecha.weekday() >= 5:  # 5 = Saturday, 6 = Sunday
        fecha += timedelta(days=1)
    return fecha