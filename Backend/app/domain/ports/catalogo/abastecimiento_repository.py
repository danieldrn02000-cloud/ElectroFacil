from abc import ABC, abstractmethod

# Puerto de una escritura conjunta de existencias y su historial.
class AbastecimientoRepository(ABC):
    @abstractmethod
    def registrar(self, actor, producto_id, delta, referencia, clave):
        pass
