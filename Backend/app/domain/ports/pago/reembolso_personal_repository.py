from abc import ABC, abstractmethod


# Decidir una solicitud no expone operaciones de Mercado Pago al caso de uso.
class ReembolsoPersonalRepository(ABC):
    @abstractmethod
    def decidir(self, actor, solicitud_id, decision, motivo): ...

    @abstractmethod
    def finalizar(self, actor, solicitud_id, codigo): ...

    @abstractmethod
    def agregar_categoria(self, actor, categoria_id): ...

    @abstractmethod
    def eliminar_categoria(self, actor, exclusion_id): ...
