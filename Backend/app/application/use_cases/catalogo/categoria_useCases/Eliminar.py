from app.domain.ports.catalogo.categoria_repository import CategoriaRepository as Repository
from app.domain.policies.permisos_catalogo import autorizar_gestion_catalogo

class Eliminar:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, id: int, *, rol_responsable: str):
        autorizar_gestion_catalogo(rol_responsable)
        self.repositorio.eliminar(id)
        return {"eliminado": True}
