from abc import ABC, abstractmethod

# Procesamiento idempotente compartido por los procesos del backend.
class VencimientoPedidoRepository(ABC):
    @abstractmethod
    def procesar(self, ahora): pass
