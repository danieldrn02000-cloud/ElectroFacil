from abc import ABC, abstractmethod


# Persistencia atómica de estado, fecha, revocaciones y aviso de la decisión administrativa.
class ModeracionRepository(ABC):
    @abstractmethod
    def aplicar(self, registro, accion, motivo, dias, actor, ahora): pass

    @abstractmethod
    def cambiar_rol(self, registro, rol, actor, ahora): pass

    @abstractmethod
    def resultado_envio(self, notificacion_id, enviado, ahora): pass

    @abstractmethod
    def tipo_notificacion(self, notificacion_id): pass

    @abstractmethod
    def preparar_reintento(self, notificacion_id, actor, ahora): pass
