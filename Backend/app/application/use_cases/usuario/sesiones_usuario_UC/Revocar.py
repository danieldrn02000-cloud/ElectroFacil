from app.domain.ports.usuario.sesiones_usuarios_repository import SesionUsuarioRepository as Repository
from datetime import datetime, timezone
from decimal import Decimal

class Revocar:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, id: int):
        entidad = self.repositorio.obtener_por_id(id)
        if entidad is None:
            return None
        if entidad.revocado_en is None:
            entidad.revocado_en = datetime.now(timezone.utc)
        return self.repositorio.actualizar(entidad, id)
