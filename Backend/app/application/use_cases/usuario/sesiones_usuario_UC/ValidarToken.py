from hashlib import sha256
from datetime import datetime, timezone
from app.domain.ports.usuario.sesiones_usuarios_repository import SesionUsuarioRepository as Repository

class ValidarToken:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, token: str):
        token_hash = sha256(token.encode("utf-8")).hexdigest()
        sesiones = self.repositorio.obtener_todos(1, 0, {"token_hash": token_hash})
        
        if not sesiones:
            return None
        sesion = sesiones[0]
        
        if not sesion.esta_vigente(datetime.now(timezone.utc)):
            return None
        return sesion
