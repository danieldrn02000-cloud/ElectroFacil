from datetime import datetime, timedelta, timezone
from hashlib import sha256
from secrets import token_urlsafe

from pwdlib import PasswordHash
from pwdlib.exceptions import UnknownHashError

from app.domain.ports.usuario.usuario_repository import UsuarioRepository
from app.domain.ports.usuario.sesiones_usuarios_repository import (
    SesionUsuarioRepository,
)
from app.application.use_cases.usuario.usuario_useCases.ObtenerPorRegistro import (
    ObtenerPorRegistro,
)
from app.domain.entities.usuario.sesiones_usuarios import SesionUsuario
from app.application.dto.outputs.sesion.resultado_inicio_sesion import (ResultadoInicioSesion)
from app.domain.policies.estado_usuario import fecha_actual_mexico, suspension_vencida, AccesoUsuarioDenegado

class CredencialesInvalidas(Exception):
    pass


class IniciarSesion:
    def __init__(
        self,
        usuarios: UsuarioRepository,
        sesiones: SesionUsuarioRepository,
    ):
        self.obtener_usuario = ObtenerPorRegistro(usuarios)
        self.usuarios = usuarios
        self.sesiones = sesiones
        self.password_hash = PasswordHash.recommended()

        # Para verificar también cuando el usuario no exista.
        self.hash_ficticio = self.password_hash.hash(token_urlsafe(32))

    def ejecutar(
        self,
        usuario_registro: int,
        password: str,
        tipo_sesion: str | None = None,
    ) -> ResultadoInicioSesion:
        duraciones = {
            "cliente": timedelta(days=30),
            "personal": timedelta(hours=8)
        }

        if tipo_sesion is not None and tipo_sesion not in duraciones:
            raise ValueError("Tipo de sesión inválido")

        #obtiene registro de usuario
        try:
            usuario = self.obtener_usuario.ejecutar(usuario_registro)
        except LookupError:
            usuario = None

        #si no hay hash, se utiliza ficticio
        hash_guardado = (
            usuario.password_hash
            if usuario is not None
            else self.hash_ficticio
        )

        try:
            coincide = self.password_hash.verify(password, hash_guardado)
        except UnknownHashError:
            coincide = False

        if usuario is None or not coincide:
            raise CredencialesInvalidas(
                "Registro o contraseña incorrectos"
            )

        ahora = datetime.now(timezone.utc)
        if suspension_vencida(usuario, fecha_actual_mexico(ahora)):
            usuario = self.usuarios.habilitar_suspension_vencida(usuario.registro, fecha_actual_mexico(ahora))
        if usuario is None or usuario.estado != "activo":
            raise CredencialesInvalidas("Inicio de sesión denegado")

        # El rol consultado al repositorio determina la duración, nunca el navegador.
        tipo_por_rol = {"cliente": "cliente", "trabajador": "personal", "administrador": "personal"}
        tipo_real = tipo_por_rol.get(usuario.rol)
        if tipo_real is None:
            raise CredencialesInvalidas("Registro o contraseña incorrectos")
        if tipo_sesion is not None and tipo_sesion != tipo_real:
            raise ValueError("Tipo de sesión no permitido para el usuario")
        tipo_sesion = tipo_real

        expira_en = ahora + duraciones[tipo_sesion]

        token = token_urlsafe(32)

        entidad = SesionUsuario(
            usuario_registro=usuario.registro,
            token_hash=sha256(token.encode("utf-8")).hexdigest(),
            expira_en=expira_en,
            tipo_sesion=tipo_sesion,
            ultima_actividad_en=ahora,
            creado_en=ahora,
            revocado_en=None,
        )

        try:
            sesion_guardada = self.sesiones.crear(entidad)
        except AccesoUsuarioDenegado as error:
            raise CredencialesInvalidas("Inicio de sesión denegado") from error

        if sesion_guardada.id is None:
            raise RuntimeError("La sesion guardada no tiene identificador")
        
        # Resultado interno para el router, no respuesta JSON directa.
        return ResultadoInicioSesion(
            token=token,
            sesion_id=sesion_guardada.id,
            usuario_registro=sesion_guardada.usuario_registro,
            rol = usuario.rol,
            tipo_sesion= sesion_guardada.tipo_sesion,
            expira_en=sesion_guardada.expira_en
        )
