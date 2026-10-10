from app.domain.ports.usuario.usuario_repository import UsuarioRepository as Repository

class ObtenerPorRegistro:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, registro: int):
        entidad = self.repositorio.obtener_por_registro(registro)
        if entidad is None:
            raise LookupError("Registro no encontrado")
        return entidad
