from abc import ABC, abstractmethod

# Operaciones completas con límites de transacción definidos.
class FlujoPedidoRepository(ABC):
    @abstractmethod
    def crear(self, actor, carrito_id, revision, fecha): pass
    @abstractmethod
    def preparar(self, actor, pedido_id, detalle_id=None): pass
    @abstractmethod
    def entregar(self, actor, pedido_id, metodo, identificacion, credencial): pass
    @abstractmethod
    def recoleccion(self, actor, pedido_id): pass
