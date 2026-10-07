from app.domain.ports.usuario.usuario_repository import UsuarioRepository
from app.domain.entities.usuario.usuario import Usuario

class CrearUsuario():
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
        if rol not in ["administrador", "trabajador", "cliente"]:
            raise ValueError("El rol debe ser 'administrador', 'trabajador' o 'cliente'")
        if rol == "cliente":
            if registro <= 0 or len(str(registro)) != 8:
                            raise ValueError("El registro debe ser un numero positivo y debe tener ocho digitos" )
            if "@" not in correo or str(registro) not in correo or not correo.endswith("@ceti.mx"):
                raise ValueError("El correo no es valido, utiliza tu correo institucional y debe contener tu registro")
        else: 
            if registro <= 0 :
                raise ValueError("El registro debe ser un numero positivo " )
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
            estado= "activo",
            creado_en= None #La base de datos lo creara automaticamente
        )

        return self.repositorio.crear(usuario)