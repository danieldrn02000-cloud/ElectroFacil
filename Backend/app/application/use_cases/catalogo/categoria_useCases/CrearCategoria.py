from app.domain.entities.catalogo.categoria import Categoria
from app.domain.ports.catalogo.categoria_repository import CategoriaRepository

class CrearCategoria():
    def __init__(self, repositorio: CategoriaRepository):
        self.repositorio = repositorio

    def ejecutar(
            self,
            nombre: str
    ) -> Categoria:
        if not nombre.strip():
            raise ValueError("El nombre no debe estar vacio")

        categoria = Categoria(
            id= None,
            nombre= nombre,
            activa= True
        )

        return self.repositorio.crear(categoria)