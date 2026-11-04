from abc import ABC, abstractmethod


# El aviso administrativo contiene motivo y contacto, sin códigos ni contraseñas.
class CorreoModeracion(ABC):
    @abstractmethod
    def enviar_moderacion(self, destinatario, contexto, clave): pass
