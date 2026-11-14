from abc import ABC, abstractmethod


# Persistir solicitudes y su cancelación sin exponer operaciones del proveedor financiero.
class ReembolsoClienteRepository(ABC):
    @abstractmethod
    def solicitar(self, actor, pedido_id, detalle_id, motivo, clave): ...

    @abstractmethod
    def cancelar(self, actor, solicitud_id): ...
