from app.domain.ports.miscelaneos.notificaciones_repository import NotificacionRepository as Repository

class ObtenerPorUsuario:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, usuario_registro: int, limite: int = 100, desplazamiento: int = 0):
        return self.repositorio.obtener_todos(limite, desplazamiento, {"usuario_registro": usuario_registro})
