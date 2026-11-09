from abc import ABC, abstractmethod

# Cambios del propietario que coordinan pedido, inventario, agenda e historial en una transacción.
class CambiosPedidoRepository(ABC):
    @abstractmethod
    def cancelar(self, actor, pedido_id): pass

    @abstractmethod
    def reprogramar(self, actor, pedido_id, fecha): pass
