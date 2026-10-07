from app.domain.ports.miscelaneos.notificaciones_repository import NotificacionRepository as Repository

class ObtenerPendientes:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, limite: int = 100, desplazamiento: int = 0):
        return self.repositorio.obtener_todos(limite, desplazamiento, {"estado": "pendiente"})
