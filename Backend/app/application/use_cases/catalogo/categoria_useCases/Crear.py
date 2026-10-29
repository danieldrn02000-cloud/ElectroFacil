from app.domain.entities.catalogo.categoria import Categoria as Entidad
from app.domain.ports.catalogo.categoria_repository import CategoriaRepository as Repository
from app.domain.policies.permisos_catalogo import autorizar_gestion_catalogo

class Crear:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(
        self,
        nombre: str,
        activa: bool = True,
        *, rol_responsable: str,
    ) -> Entidad:
        autorizar_gestion_catalogo(rol_responsable)
        datos = {
            "nombre": nombre,
            "activa": activa,
        }
        datos['nombre'] = datos['nombre'].strip()
        if not datos['nombre'] or len(datos['nombre']) > 100:
            raise ValueError('El nombre es obligatorio y admite hasta 100 caracteres')
        datos["id"] = None
        entidad = Entidad(**datos)
        return self.repositorio.crear(entidad)
