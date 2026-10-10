from app.domain.entities.catalogo.categoria import Categoria as Entidad
from app.domain.ports.catalogo.categoria_repository import CategoriaRepository as Repository

class Crear:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(
        self,
        nombre: str,
        activa: bool = True,
    ) -> Entidad:
        datos = {
            "nombre": nombre,
            "activa": activa,
        }
        if not datos['nombre'].strip():
            raise ValueError('Nombre requerido')
        datos["id"] = None
        entidad = Entidad(**datos)
        return self.repositorio.crear(entidad)
