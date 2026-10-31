from app.domain.ports.catalogo.categoria_repository import CategoriaRepository as Repository
from app.domain.policies.permisos_catalogo import autorizar_gestion_catalogo
from app.domain.policies.eliminacion_categoria import validar_eliminacion_categoria

class Eliminar:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, id: int, *, rol_responsable: str):
        autorizar_gestion_catalogo(rol_responsable)
        if self.repositorio.obtener_por_id(id) is None:
            raise LookupError("Categoría no encontrada")
        validar_eliminacion_categoria(self.repositorio.tiene_productos(id))
        self.repositorio.eliminar(id)
        return {"eliminado": True}
