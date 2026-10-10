from app.domain.ports.usuario.usuario_repository import UsuarioRepository as Repository

class Eliminar:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, registro: int):
        self.repositorio.eliminar(registro)
        return {"eliminado": True}
