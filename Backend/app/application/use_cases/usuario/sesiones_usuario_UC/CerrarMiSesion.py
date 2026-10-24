from app.application.use_cases.usuario.sesiones_usuario_UC.ValidarToken import ValidarToken
from app.application.use_cases.usuario.sesiones_usuario_UC.Revocar import Revocar
from app.domain.ports.usuario.sesiones_usuarios_repository import SesionUsuarioRepository


class CerrarMiSesion:
    # Cierre idempotente: revocar solo la sesión identificada por el token actual.
    def __init__(self, sesiones: SesionUsuarioRepository):
        self.validar = ValidarToken(sesiones)
        self.revocar = Revocar(sesiones)

    def ejecutar(self, token: str | None) -> None:
        if not token:
            return
        sesion = self.validar.ejecutar(token)
        if sesion is not None:
            self.revocar.ejecutar(sesion.id)
