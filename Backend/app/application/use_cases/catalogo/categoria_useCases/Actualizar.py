from app.domain.entities.catalogo.categoria import Categoria as Entidad
from app.domain.ports.catalogo.categoria_repository import CategoriaRepository as Repository


class Actualizar:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, id: int, cambios: dict) -> Entidad:
        if not cambios:
            raise ValueError("Envia al menos un cambio")
        permitidos = ('nombre', 'activa')
        if any(campo not in permitidos for campo in cambios):
            raise ValueError("Campo no modificable")
        if any(valor is None and campo not in [] for campo, valor in cambios.items()):
            raise ValueError("El campo no admite null")
        actual = self.repositorio.obtener_por_id(id)
        if actual is None:
            raise LookupError("Registro no encontrado")
        datos = vars(actual).copy()
        datos.update(cambios)
        if not datos['nombre'].strip():
            raise ValueError('Nombre requerido')
        entidad = Entidad(**datos)
        return self.repositorio.actualizar(entidad, id)
