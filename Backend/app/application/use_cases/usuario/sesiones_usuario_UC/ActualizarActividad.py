from app.domain.ports.usuario.sesiones_usuarios_repository import SesionUsuarioRepository as Repository
from datetime import datetime, timezone
from decimal import Decimal

class ActualizarActividad:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, id: int):
        entidad = self.repositorio.obtener_por_id(id)

        if entidad is None:
            return None
        
        ahora = datetime.now(timezone.utc)

        # Comprobar antes de escribir: una sesión vencida no se puede revivir.
        if not entidad.esta_vigente(ahora):
            raise ValueError("La sesion ya no es valida")
        
        entidad.ultima_actividad_en = ahora
        # La actividad no modifica el vencimiento fijo de cliente o personal.
        return self.repositorio.actualizar(entidad, id)
