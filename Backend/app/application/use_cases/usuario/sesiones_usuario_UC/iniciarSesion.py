from app.domain.ports.usuario.sesiones_usuarios_repository import SesionUsuarioRepository as SesionRepository
from app.domain.ports.usuario.usuario_repository import UsuarioRepository as UsuarioRepository
from app.application.use_cases.usuario.usuario_useCases.ObtenerPorRegistro import ObtenerPorRegistro
from app.domain.entities.usuario.sesiones_usuarios import SesionUsuario
from app.domain.entities.usuario.usuario import Usuario 
from datetime import datetime, date, timezone, timedelta
from pwdlib import PasswordHash
from hashlib import sha256
from pwdlib.exceptions import UnknownHashError
from secrets import token_urlsafe

class IniciarSesion:
    def __init__(self, sesiones: SesionRepository, db):
        self.sesiones = sesiones
        self.db= db
        self.password_hash = PasswordHash.recommended()
    def ejecutar(
        self,
        usuario_registro: int,
        password: str,
        tipo_sesion: str
    ) -> SesionUsuario:
        if tipo_sesion not in ("personal","temporal","cliente"):
            raise ValueError("Tipo de sesion invalido")
        if tipo_sesion== "cliente":
            duracion: timedelta = timedelta(days=30)
        if tipo_sesion=="personal":
            duracion: timedelta = timedelta(hours=8)

        #obtener usuario por registro
        usuario = ObtenerPorRegistro(UsuarioRepository(self.db)).ejecutar(usuario_registro)
        hash_guardado = usuario.password_hash

        try:
            coincide = self.password_hash.verify(password, hash_guardado) #se verifica que coincidan
        except UnknownHashError:
            coincide= False

        if usuario is None or not coincide or usuario.estado!="activo":
            raise ValueError("Registro o contraseñas incorrectos")

        ahora= datetime.now(timezone.utc)
        expira_en = ahora + duracion
        token = token_urlsafe(32) #se genera el hash
        

        entidad = SesionUsuario(
            usuario_registro=usuario_registro,
            token_hash=sha256(token.encode("utf-8")).hexdigest(),
            expira_en=expira_en,
            tipo_sesion=tipo_sesion,
            ultima_actividad_en=ahora,
            creado_en=ahora,
            revocado_en=None
        )
        return self.sesiones.crear(entidad)
