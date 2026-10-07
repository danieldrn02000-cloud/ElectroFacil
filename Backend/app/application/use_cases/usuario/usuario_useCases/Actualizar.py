from app.domain.ports.usuario.usuario_repository import UsuarioRepository
from app.domain.entities.usuario.usuario import Usuario


class ActualizarUsuario():
    def __init__(self, repositorio: UsuarioRepository):
        self.repositorio = repositorio

    def ejecutar(
            self,
            registro: int,
            nombre: str,
            apellidos: str,
            correo: str,
            password: str,
            rol: str
    ) -> Usuario:
        #validaciones:
        if not nombre.strip():
            raise ValueError("El nombre no debe estar vacio")
        if not apellidos.strip():
            raise ValueError("Los apellidos no deben estar vacios")
        if not correo.strip():
            raise ValueError("El correo no debe estar vacio")
        if rol == "cliente":
            if "@" not in correo or str(registro) not in correo or not correo.endswith("@ceti.mx"):
                raise ValueError("El correo no es valido, utiliza tu correo institucional y debe contener tu registro")
        else: 
            if "@" not in correo or "." not in correo:
                raise ValueError("El correo no es valido")
        if len(password) < 8 or not any(char.isdigit() for char in password):
            raise ValueError("La contraseña debe tener al menos 8 caracteres y almenos un numero")


        usuario = Usuario(
            registro= registro,
            nombre= nombre,
            apellidos= apellidos,
            correo= correo,
            rol= rol,
            password_hash= password,
            estado= None,
            creado_en= None
        )

        return self.repositorio.actualizar(usuario, registro)