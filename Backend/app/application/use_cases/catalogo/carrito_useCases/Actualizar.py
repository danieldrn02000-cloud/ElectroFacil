from app.domain.ports.catalogo.carrito_repository import CarritoRepository as Repository
from app.domain.entities.catalogo.carrito import Carrito as Entidad
from app.domain.ports.usuario.usuario_repository import UsuarioRepository 

class Actualizar():
    def __init__(self, repositorio: Repository, repositorioUsuario : UsuarioRepository, id: int):
        self.repositorio = repositorio
        self.repositorioUsuario = repositorioUsuario
        self.id = id

    def ejecutar(
            self,
            registro_usuario: int
    ) -> Entidad:
        #validaciones:
        usuario = self.repositorioUsuario.obtener_por_id(registro_usuario)

        if usuario == False:
            raise ValueError("El usuario no existe")
        
        entidad = Entidad(
            registro_usuario=registro_usuario,
            estado = True,
            creado_en= None,
            id= None
        )

        return self.repositorio.actualizar(entidad, self.id)