from app.domain.entities.usuario.usuario import Usuario as Entidad
from app.domain.ports.usuario.usuario_repository import UsuarioRepository as Repository
from pwdlib import PasswordHash

class Crear:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio


    def ejecutar(
        self,
        registro: int,
        nombre: str,
        apellidos: str,
        correo: str,
        password_hash: str,
        rol: str = "cliente",
        estado: str = "activo",
    ) -> Entidad:
        datos = {
            "registro": registro,
            "nombre": nombre,
            "apellidos": apellidos,
            "correo": correo,
            "password_hash": password_hash,
            "rol": rol,
            "estado": estado,
        }
        if datos['registro'] <= 0:
            raise ValueError('Registro invalido')
        if datos['rol'] not in ('cliente', 'trabajador', 'administrador'):
            raise ValueError('Rol invalido')
        if datos['rol'] == 'cliente' and len(str(datos['registro'])) != 8:
            raise ValueError('El registro del cliente debe tener ocho digitos')
        if datos['estado'] not in ('activo', 'suspendido', 'baja'):
            raise ValueError('Estado invalido')
        if any(not datos[c].strip() for c in ('nombre', 'apellidos', 'correo', 'password_hash')):
            raise ValueError('Completa los datos del usuario')
        if '@' not in datos['correo'] or '.' not in datos['correo']:
            raise ValueError('Ingresa un correo valido')
        if datos['rol'] == 'cliente' and "ceti.mx" not in datos['correo']:
            raise ValueError('El cliente debe ingresar un correo institucional')

        #Generar hash con argon2
        gestor_password = PasswordHash.recommended()
        datos["password_hash"] = gestor_password.hash(password_hash)
        datos["creado_en"] = None
        entidad = Entidad(**datos)
        return self.repositorio.crear(entidad)
