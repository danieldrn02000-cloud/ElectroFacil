from abc import ABC, abstractmethod

# Puerto de persistencia para intentos de compra previos al pedido comercial.
class CheckoutRepository(ABC):
    @abstractmethod
    def iniciar(self, actor, solicitud): ...
    @abstractmethod
    def consultar(self, actor, id): ...
    @abstractmethod
    def confirmar(self, pago): ...
