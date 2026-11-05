from abc import ABC, abstractmethod


# Un carrito pertenece a la identidad autenticada; el cierre de mostrador es una sola transacción.
class CarritoActualRepository(ABC):
    @abstractmethod
    def obtener(self, actor): pass

    @abstractmethod
    def agregar(self, actor, producto_id, cantidad): pass

    @abstractmethod
    def cambiar(self, actor, item_id, delta): pass

    @abstractmethod
    def quitar(self, actor, item_id): pass

    @abstractmethod
    def vender_mostrador(self, actor, carrito_id, revision, metodo, ahora): pass

    @abstractmethod
    def franjas_no_disponibles(self): pass
