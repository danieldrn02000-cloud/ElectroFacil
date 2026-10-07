from datetime import datetime, timezone
from app.domain.ports.usuario.sesiones_usuarios_repository import SesionUsuarioRepository as Repository

class RevocarTodasDelUsuario:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, usuario_registro: int):
        desplazamiento = 0
        cantidad = 0
        while True:
            sesiones = self.repositorio.obtener_todos(100, desplazamiento, {"usuario_registro": usuario_registro})
            if not sesiones:
                return cantidad
            for sesion in sesiones:
                if sesion.revocado_en is None:
                    # Recargar con bloqueo antes de actualizar.
                    sesion = self.repositorio.obtener_por_id(sesion.id)
                    sesion.revocado_en = datetime.now(timezone.utc)
                    self.repositorio.actualizar(sesion, sesion.id)
                    cantidad += 1
            desplazamiento += len(sesiones)
