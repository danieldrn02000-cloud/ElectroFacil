from app.domain.entities.usuario.usuario import Usuario as Entidad
from app.domain.ports.usuario.usuario_repository import UsuarioRepository as Repository
from pwdlib import PasswordHash

class Actualizar:
    def __init__(self, repositorio: Repository):
        self.repositorio = repositorio

    def ejecutar(self, registro: int, cambios: dict) -> Entidad:

        if not cambios:
            raise ValueError("Envia al menos un cambio")
        permitidos = ('nombre', 'apellidos', 'correo', 'password_hash', 'rol', 'estado')
        if any(campo not in permitidos for campo in cambios):
            raise ValueError("Campo no modificable")
        if any(valor is None and campo not in [] for campo, valor in cambios.items()):
            raise ValueError("El campo no admite null")

        #busca usuario actual:
        actual = self.repositorio.obtener_por_registro(registro)
        if actual is None:
            raise LookupError("Registro no encontrado")
        
        datos = vars(actual).copy()
        datos.update(cambios)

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

        #Generar hash con argon2
        # El campo de entrada conserva su nombre actual, pero contiene texto
        # original. Si no se envía, mantener exactamente el hash recuperado.
        if 'password_hash' in cambios:
            gestor_password = PasswordHash.recommended()
            datos['password_hash'] = gestor_password.hash(cambios['password_hash'])

        entidad = Entidad(**datos)
        return self.repositorio.actualizar(entidad, registro)
