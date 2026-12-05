from app.domain.entities.catalogo.categoria import Categoria as Entidad
from app.domain.ports.catalogo.categoria_repository import CategoriaRepository as Repository
from app.domain.policies.permisos_catalogo import autorizar_gestion_catalogo


class Actualizar:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, id: int, cambios: dict, *, rol_responsable: str) -> Entidad:
        autorizar_gestion_catalogo(rol_responsable)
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
        datos['nombre'] = datos['nombre'].strip()

        if not datos['nombre'] or len(datos['nombre']) > 100:
            raise ValueError('El nombre es obligatorio y admite hasta 100 caracteres')
        
        entidad = Entidad(**datos)
        return self.repositorio.actualizar(entidad, id, campos=tuple(cambios))
