from app.domain.ports.usuario.sesiones_usuarios_repository import SesionUsuarioRepository as Repository
from datetime import datetime, timedelta, timezone
from decimal import Decimal

class ActualizarActividad:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, id: int):
        entidad = self.repositorio.obtener_por_id(id)
        if entidad is None:
            return None
        ahora = datetime.now(timezone.utc)
        if entidad.revocado_en is not None or entidad.expira_en <= ahora:
            raise ValueError("La sesion ya no es valida")
        entidad.ultima_actividad_en = ahora
        # Solo la sesión temporal renueva su vencimiento con actividad válida.
        if entidad.tipo_sesion == "temporal":
            entidad.expira_en = ahora + timedelta(minutes=15)
        return self.repositorio.actualizar(entidad, id)
