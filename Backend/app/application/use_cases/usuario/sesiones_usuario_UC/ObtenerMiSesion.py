from app.application.use_cases.usuario.sesiones_usuario_UC.AutenticarSesion import (
    AutenticarSesion,
    SesionNoValida,
)


# Compatibilidad del caso de perfil: comparte la autenticación sin repetir sus reglas.
class ObtenerMiSesion(AutenticarSesion):
    pass
