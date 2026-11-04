from dataclasses import dataclass, field
from datetime import datetime, timedelta
from hmac import compare_digest


# Reglas de vigencia, consumo, envíos e intentos independientes de HTTP y PostgreSQL.
@dataclass
class RegistroPendiente:
    id: str
    registro: int
    correo: str
    datos: dict = field(repr=False)
    token_hash: str = field(repr=False)
    codigo_hash: str = field(repr=False)
    expira_en: datetime
    ultimo_envio_en: datetime
    ventana_en: datetime
    envios: int = 0
    intentos: int = 0
    bloqueado_hasta: datetime | None = None
    consumido_en: datetime | None = None
    proposito: str = "registro"
    actor_registro: int | None = None
    verificado_en: datetime | None = None
    recuperacion_hash: str | None = field(default=None, repr=False)
    recuperacion_expira_en: datetime | None = None

    def renovar(self, ahora):
        if self.consumido_en:
            raise ValueError("Este registro ya fue confirmado. Inicia sesión.")
        
        if self.bloqueado_hasta and ahora < self.bloqueado_hasta:
            raise LimiteRegistro("Demasiados intentos. Espera diez minutos antes de solicitar otro código.")
        
        if self.envios and ahora < self.ultimo_envio_en + timedelta(seconds=60):
            raise LimiteRegistro("Espera un minuto entre envíos de código.")
        
        if ahora >= self.ventana_en + timedelta(hours=1):
            self.ventana_en, self.envios = ahora, 0

        if self.envios >= 10:
            raise LimiteRegistro("Se alcanzó el límite de diez envíos por hora. Inténtalo más tarde.")
        
        if ahora >= self.expira_en:
            self.intentos = 0

        self.envios += 1
        self.ultimo_envio_en = ahora
        self.expira_en = ahora + timedelta(minutes=10)

    def verificar(self, hash_recibido, ahora):
        if self.consumido_en:
            raise ValueError("Este código ya fue utilizado. Inicia sesión.")
        if self.bloqueado_hasta and ahora < self.bloqueado_hasta:
            raise LimiteRegistro("Demasiados intentos. Espera diez minutos.")
        if ahora >= self.expira_en:
            raise ValueError("El código venció. Solicita uno nuevo.")
        
        if not compare_digest(self.codigo_hash, hash_recibido):
            self.intentos += 1
            if self.intentos >= 10:
                self.bloqueado_hasta = ahora + timedelta(minutes=10)
                raise LimiteRegistro("Demasiados intentos. Espera diez minutos.")
            raise ValueError("Código inválido.")


class LimiteRegistro(ValueError):
    pass
