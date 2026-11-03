from abc import ABC, abstractmethod


# Puerto de correo: el caso de uso no depende del SDK de Resend.
class CorreoRegistro(ABC):
    @abstractmethod
    def enviar_codigo(self, destinatario: str, codigo: str, clave: str, proposito: str = "registro") -> None: pass
