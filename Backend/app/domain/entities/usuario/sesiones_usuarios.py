from datetime import datetime, date, timezone, timedelta
from decimal import Decimal
from uuid import UUID, uuid4

class SesionUsuario:
    def __init__(
        self,
        usuario_registro: int,
        token_hash: str,
        expira_en: datetime,
        tipo_sesion: str,
        ultima_actividad_en: datetime = None,
        creado_en: datetime = None,
        revocado_en: datetime | None = None,
        id: int | None = None,
    ) -> None:
        self.usuario_registro = usuario_registro
        self.token_hash = token_hash
        self.expira_en = expira_en
        self.tipo_sesion = tipo_sesion
        self.ultima_actividad_en = ultima_actividad_en
        self.creado_en = creado_en
        self.revocado_en = revocado_en
        self.id = id

    # Vigencia: vencimiento fijo para todas y límite de inactividad para temporales.
    def esta_vigente(self, ahora: datetime) -> bool:
        if self.revocado_en is not None or self.expira_en <= ahora:
            return False
        if self.tipo_sesion == "temporal":
            return (
                self.ultima_actividad_en is not None
                and ahora < self.ultima_actividad_en + timedelta(minutes=15)
            )
        return True
