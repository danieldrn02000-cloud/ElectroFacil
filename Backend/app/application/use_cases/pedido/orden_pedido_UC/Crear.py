from app.domain.entities.pedido.orden_pedido import OrdenPedido as Entidad
from app.domain.ports.pedido.orden_pedido_repository import OrdenPedidoRepository as Repository
from decimal import Decimal

class Crear:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(
        self,
        registro_usuario: int,
        franja_id: int,
        metodo_pago: str,
        total: Decimal,
        clave_idempotencia: str,
        estado_pago: str = "pendiente",
    ) -> Entidad:
        datos = {
            "registro_usuario": registro_usuario,
            "franja_id": franja_id,
            "metodo_pago": metodo_pago,
            "total": total,
            "clave_idempotencia": clave_idempotencia,
            "estado_pago": estado_pago,
        }
        if datos['registro_usuario'] <= 0 or datos['franja_id'] <= 0:
            raise ValueError('Usuario y franja requeridos')
        if datos['metodo_pago'] not in ('fisico', 'virtual'):
            raise ValueError('Selecciona fisico o virtual')
        if datos['total'] < 0 or not datos['total'].is_finite():
            raise ValueError('Total invalido')
        if not datos['clave_idempotencia'].strip():
            raise ValueError('Clave de idempotencia requerida')
        if datos['estado_pago'] not in ('pendiente', 'finalizado'):
            raise ValueError('Al crear, el pago debe estar pendiente o finalizado')
        if datos['metodo_pago'] == 'virtual' and datos['estado_pago'] != 'finalizado':
            raise ValueError('El pago virtual debe estar confirmado antes de crear el pedido')
        if self.repositorio.obtener_todos(limite=1, filtros={"clave_idempotencia": datos["clave_idempotencia"]}):
            raise ValueError("La clave ya fue utilizada")
        entidad = Entidad(**datos)
        return self.repositorio.crear(entidad)
