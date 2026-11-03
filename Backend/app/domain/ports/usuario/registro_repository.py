from abc import ABC, abstractmethod


# Puerto transaccional del registro pendiente y sus notificaciones, sin SDK ni modelos ORM.
class RegistroRepository(ABC):
    @abstractmethod
    def preparar(self, datos, token_hash, codigo_hash, ahora, token_anterior=None, proposito="registro", actor_registro=None, destinatario=None): pass
    @abstractmethod
    def obtener(self, token_hash): pass
    @abstractmethod
    def resultado_correo(self, notificacion_id, enviado, ahora): pass
    @abstractmethod
    def confirmar(self, token_hash, codigo_hash, ahora, sesion): pass
    @abstractmethod
    def estado_correo(self, registro_id): pass
