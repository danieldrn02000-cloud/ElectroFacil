from app.domain.ports.usuario.sesiones_usuarios_repository import SesionUsuarioRepository as Repository
from app.domain.entities.usuario.sesiones_usuarios import SesionUsuario as Entidad
from datetime import datetime, date, timezone
from decimal import Decimal
from uuid import UUID, uuid4

class ObtenerTodos:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, limite: int = 100, desplazamiento: int = 0, filtros: dict | None = None):
        return self.repositorio.obtener_todos(limite, desplazamiento, filtros)
