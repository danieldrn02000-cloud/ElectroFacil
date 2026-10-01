from app.domain.ports.pedido.orden_pedido_repository import OrdenPedidoRepository as Repository
from app.domain.entities.pedido.orden_pedido import OrdenPedido as Entidad
from decimal import Decimal
class Crear():
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(
            self,
            registro_usuario: int,
            franja_id : int,
            metodo_pago : str,
            total: Decimal,
            clave_idempotencia: str,
            estado_pago: str | None = "pendiente"
    ) -> Entidad:
        #se busca que la clave no sea la misma, asi no se repite una accion
        clave_comparacion = self.repositorio.obtener_todos()
        for c in clave_comparacion:
            if c.clave_idempotencia == clave_idempotencia:
                raise ValueError("Esta accion ya fue realizada")

        if metodo_pago not in ["fisico", "virtual"]:
                raise ValueError("Metodo de pago inválido")

        if metodo_pago == "virtual" and estado_pago != "finalizado":
                raise ValueError("El pedido se debe pagar primero")
                    
        entidad = Entidad(
            registro_usuario= registro_usuario,
            franja_id= franja_id,
            metodo_pago= metodo_pago,
            total= total,
            clave_idempotencia= clave_idempotencia,
            estado_pago= estado_pago
        )

        return self.repositorio.crear(entidad)