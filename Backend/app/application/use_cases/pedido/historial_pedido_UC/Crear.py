from app.domain.entities.pedido.historial_pedido import HistorialPedido as Entidad
from app.domain.ports.pedido.historial_pedido_repository import HistorialPedidoRepository as Repository

class Crear:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(
        self,
        orden_pedido_id: int,
        tipo_evento: str,
        clave_evento: str,
        usuario_id: int
    ) -> Entidad:
        datos = {
            "orden_pedido_id": orden_pedido_id,
            "tipo_evento": tipo_evento,
            "clave_evento": clave_evento,
            "usuario_id": usuario_id
        }
        if datos['orden_pedido_id'] <= 0 or datos['usuario_id'] <= 0:
            raise ValueError('Pedido y usuario requeridos')
        if not datos['tipo_evento'].strip() or not datos['clave_evento'].strip():
            raise ValueError('Evento y clave requeridos')
        if self.repositorio.obtener_todos(limite=1, filtros={"clave_evento": datos["clave_evento"]}):
            raise ValueError("La clave ya fue utilizada")
        entidad = Entidad(**datos)
        return self.repositorio.crear(entidad)
