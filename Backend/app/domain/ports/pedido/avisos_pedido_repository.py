from abc import ABC, abstractmethod

# Persistencia del último evento y de la lectura individual del personal.
class AvisosPedidoRepository(ABC):
    @abstractmethod
    def estado(self, registro): pass
    @abstractmethod
    def reconocer(self, registro, hasta): pass
