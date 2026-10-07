from app.domain.ports.miscelaneos.notificaciones_repository import NotificacionRepository as Repository
from datetime import datetime, timezone
from decimal import Decimal

class RegistrarResultadoIntento:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, id: int, enviado: bool, error: str | None = None):
        entidad = self.repositorio.obtener_por_id(id)
        if entidad is None:
            return None
        if entidad.estado == "enviado" or entidad.intentos >= 5:
            raise ValueError("No se permiten mas intentos")
        
        entidad.intentos += 1
        entidad.ultimo_intento_en = datetime.now(timezone.utc)
        entidad.estado = "enviado" if enviado else "fallido"
        entidad.enviado_en = entidad.ultimo_intento_en if enviado else None
        entidad.error = None if enviado else error
        return self.repositorio.actualizar(entidad, id)
