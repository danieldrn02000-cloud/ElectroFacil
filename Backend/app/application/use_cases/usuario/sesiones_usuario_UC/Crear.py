from app.domain.ports.usuario.sesiones_usuarios_repository import SesionUsuarioRepository as Repository
from app.domain.entities.usuario.sesiones_usuarios import SesionUsuario as Entidad
from datetime import datetime, date, timezone
from decimal import Decimal
from uuid import UUID, uuid4

class Crear:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(
        self,
        usuario_registro: int,
        token_hash: str,
        expira_en: datetime,
        tipo_sesion: str,
    ) -> Entidad:
        
        if expira_en.tzinfo is None or expira_en <= datetime.now(timezone.utc):
            raise ValueError("La expiracion debe ser futura y tener zona horaria")
        
        if tipo_sesion not in ("cliente", "personal") or len(token_hash) != 64 or any(c not in "0123456789abcdef" for c in token_hash):
            raise ValueError("Tipo de sesion o hash SHA-256 invalido")
        
        entidad = Entidad(
            usuario_registro=usuario_registro,
            token_hash=token_hash,
            expira_en=expira_en,
            tipo_sesion=tipo_sesion,
        )
        return self.repositorio.crear(entidad)
