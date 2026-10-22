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

class CredencialesInvalidas(Exception):
    pass


class IniciarSesion:
    def __init__(
        self,
        usuarios: UsuarioRepository,
        sesiones: SesionUsuarioRepository,
    ):
        self.obtener_usuario = ObtenerPorRegistro(usuarios)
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
            "personal": timedelta(hours=8),
            "temporal": timedelta(minutes=15),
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

        if usuario is None or not coincide or usuario.estado != "activo":
            raise CredencialesInvalidas(
                "Registro o contraseña incorrectos"
            )

        # La sesión normal se determina después de autenticar, nunca por la URL.
        if tipo_sesion is None:
            tipo_sesion = "cliente" if usuario.rol == "cliente" else "personal"

        # Impide que un cliente elija una sesión de personal.
        if (
            usuario.rol == "cliente" and tipo_sesion == "personal"
        ) or (
            usuario.rol != "cliente" and tipo_sesion == "cliente"
        ):
            raise ValueError("Tipo de sesión no permitido para el usuario")

        ahora = datetime.now(timezone.utc)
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

        sesion_guardada = self.sesiones.crear(entidad)

        if sesion_guardada.id is None:
            raise RuntimeError("La seion guardada no tiene identificador")
        
        # Resultado interno para el router, no respuesta JSON directa.
        return ResultadoInicioSesion(
            token=token,
            sesion_id=sesion_guardada.id,
            usuario_registro=sesion_guardada.usuario_registro,
            rol = usuario.rol,
            tipo_sesion= sesion_guardada.tipo_sesion,
            expira_en=sesion_guardada.expira_en
        )
