from abc import ABC, abstractmethod

# La aplicación no depende del generador aleatorio ni del formato de cifrado.
class CredencialesRecoleccion(ABC):
    @abstractmethod
    def generar(self, pedido_id): pass

    @abstractmethod
    def revelar(self, cifrado, pedido_id): pass

    @abstractmethod
    def verificar(self, pedido_id, tipo, valor, token_hash, codigo_hash, password_hash=None): pass
