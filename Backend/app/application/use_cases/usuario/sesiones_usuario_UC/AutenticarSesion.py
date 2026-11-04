from app.application.dto.outputs.sesion.resultado_mi_sesion import ResultadoMiSesion
from app.application.use_cases.usuario.sesiones_usuario_UC.ActualizarActividad import ActualizarActividad
from app.application.use_cases.usuario.sesiones_usuario_UC.ValidarToken import ValidarToken
from app.application.use_cases.usuario.usuario_useCases.ObtenerPorRegistro import ObtenerPorRegistro
from app.domain.ports.usuario.sesiones_usuarios_repository import SesionUsuarioRepository
from app.domain.ports.usuario.usuario_repository import UsuarioRepository


class SesionNoValida(Exception):
    """El adaptador HTTP traduce este fallo a 401."""


class AutenticarSesion:
    # Dependencias de aplicación: contratos de repositorio y casos ya existentes.
    def __init__(self, usuarios: UsuarioRepository, sesiones: SesionUsuarioRepository):
        self.validar_token = ValidarToken(sesiones)
        self.obtener_usuario = ObtenerPorRegistro(usuarios)
        self.actualizar_actividad = ActualizarActividad(sesiones)

    def ejecutar(self, token: str | None, actualizar_actividad: bool = True) -> ResultadoMiSesion:
        # La identidad procede del token validado, nunca de un registro del navegador.
        if not token:
            raise SesionNoValida("Tu sesión no es válida o ha expirado. Inicia sesión nuevamente.")
        sesion = self.validar_token.ejecutar(token) #obtiene sesion
        if sesion is None:
            raise SesionNoValida("Tu sesión no es válida o ha expirado. Inicia sesión nuevamente.")

        try:
            usuario = self.obtener_usuario.ejecutar(sesion.usuario_registro)  #obtiene registro
        except LookupError as error:
            raise SesionNoValida("Tu sesión no es válida o ha expirado. Inicia sesión nuevamente.") from error
        if usuario.estado != "activo":
            raise SesionNoValida("Tu sesión no es válida o ha expirado. Inicia sesión nuevamente.")

        # Las peticiones de negocio registran actividad; la consulta de vigencia solo lee.
        if actualizar_actividad:
            try:
                sesion = self.actualizar_actividad.ejecutar(sesion.id)  #consulta id
            except ValueError as error:
                raise SesionNoValida("Tu sesión no es válida o ha expirado. Inicia sesión nuevamente.") from error
        if sesion is None:
            raise SesionNoValida("Tu sesión no es válida o ha expirado. Inicia sesión nuevamente.")

        # Construir una salida pública; no serializar la entidad de usuario completa.
        return ResultadoMiSesion(
            registro=usuario.registro,
            nombre=usuario.nombre,
            apellidos=usuario.apellidos,
            correo=usuario.correo,
            rol=usuario.rol,
            estado=usuario.estado,
            cuenta_creada_en=usuario.creado_en,
            sesion_creada_en=sesion.creado_en,
            ultima_actividad_en=sesion.ultima_actividad_en,
            expira_en=sesion.expira_en,
            tipo_sesion=sesion.tipo_sesion,
        )
