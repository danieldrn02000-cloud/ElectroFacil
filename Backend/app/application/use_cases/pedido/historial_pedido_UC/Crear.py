from app.domain.ports.pedido.historial_pedido_repository import HistorialPedidoRepository as Repository
from app.domain.entities.pedido.historial_pedido import HistorialPedido as Entidad

class Crear():
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(
            self,
            orden_pedido_id: int,
            tipo_evento: str,
            clave_evento: str,
            usuario_id: int
    ) -> Entidad:
        #comprobamos que la clave del evento no se repita
        claves_creadas = self.repositorio.obtener_todos();
        for c in claves_creadas:
            if c.clave_evento == clave_evento:
                raise ValueError("La clave del evento ya existe, no se puede crear un historial de pedido con la misma clave de evento.")
                    
        entidad = Entidad(
            orden_pedido_id= orden_pedido_id,
            tipo_evento= tipo_evento,
            clave_evento= clave_evento,
            usuario_id= usuario_id
        )

        return self.repositorio.crear(entidad)