from abc import abstractmethod
from app.domain.ports.usuario.registro_repository import RegistroRepository


# Operaciones de cuenta atómicas; ninguna clave ni sesión original sale del backend.
class CuentaRepository(RegistroRepository):
    @abstractmethod
    def usuario(self, registro): pass

    @abstractmethod
    def confirmar_alta(self, token_hash, codigo_hash, ahora, actor): pass

    @abstractmethod
    def verificar_recuperacion(self, token_hash, codigo_hash, recuperacion_hash, ahora): pass

    @abstractmethod
    def obtener_recuperacion(self, recuperacion_hash, ahora): pass

    @abstractmethod
    def restablecer(self, recuperacion_hash, password_hash, token_sesion_hash, ahora): pass

    @abstractmethod
    def cambiar_password(self, registro, hash_anterior, hash_nuevo, sesion_hash, ahora): pass

    @abstractmethod
    def para_notificacion(self, notificacion_id, actor): pass

    @abstractmethod
    def preparar_reintento(self, notificacion_id, token_hash, codigo_hash, ahora, actor): pass
