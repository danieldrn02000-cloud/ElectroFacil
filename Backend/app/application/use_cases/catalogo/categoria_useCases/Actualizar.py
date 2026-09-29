from app.domain.entities.catalogo.categoria import Categoria
from app.domain.ports.catalogo.categoria_repository import CategoriaRepository

class Actualizar():
    def __init__(self, repositorio: CategoriaRepository):
        self.repositorio = repositorio

    def ejecutar(
            self,
            id:int,
            nombre: str
    ) -> Categoria:
        if not nombre.strip():
            raise ValueError("El nombre no debe estar vacio")

        categoria = Categoria(
            id= id,
            nombre= nombre,
            activa=True
        )

        return self.repositorio.actualizar(categoria,id)