from datetime import datetime, date, timezone
from decimal import Decimal
from uuid import UUID, uuid4

class Notificacion:
    def __init__(
        self,
        usuario_registro: int | None, # La verificación de correo precede al alta del usuario.
        tipo: str,
        destinatario: str,
        clave_evento: str,
        estado: str = 'pendiente',
        intentos: int = 0,
        creado_en: datetime = None,
        ultimo_intento_en: datetime | None = None,
        enviado_en: datetime | None = None,
        error: str | None = None,
        id: int | None = None,
    ) -> None:
        self.usuario_registro = usuario_registro
        self.tipo = tipo
        self.destinatario = destinatario
        self.clave_evento = clave_evento
        self.estado = estado
        self.intentos = intentos
        self.creado_en = creado_en
        self.ultimo_intento_en = ultimo_intento_en
        self.enviado_en = enviado_en
        self.error = error
        self.id = id
