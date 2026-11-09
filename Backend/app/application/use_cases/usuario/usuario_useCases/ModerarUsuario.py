from datetime import datetime, timezone
from app.domain.ports.usuario.moderacion_repository import ModeracionRepository
from app.domain.ports.miscelaneos.correo_moderacion import CorreoModeracion
from app.domain.policies.moderacion_usuario import validar_restriccion


# Coordina la decisión y el aviso: un fallo de correo no vuelve a habilitar la cuenta.
class ModerarUsuario:
    def __init__(self, repo: ModeracionRepository, correo: CorreoModeracion):
        self.repo, self.correo = repo, correo

    def ejecutar(self, registro, accion, actor, motivo=None, dias=None):
        if actor.rol != "administrador":
            raise PermissionError("Solo un administrador puede realizar esta operación.")
        
        if accion in {"suspender", "baja"}:
            validar_restriccion(accion, motivo, dias)

        resultado, aviso = self.repo.aplicar(registro, accion, motivo, dias, actor, datetime.now(timezone.utc))

        #selección de texto de mensaje según la acción realizada
        mensajes = {"suspender": "Usuario suspendido y sesiones cerradas.", "baja": "Usuario dado de baja y sesiones cerradas.",
                    "reactivar": "Baja/suspensión anulada. El usuario puede volver a iniciar sesión.", "cerrar_sesiones": "Sesiones del usuario cerradas."}
        resultado["mensaje"] = mensajes[accion]
        
        if aviso:
            enviado = self._enviar(aviso)
            resultado["correo_enviado"] = enviado

            if not enviado:
                resultado["mensaje"] += " No se pudo enviar el correo; puedes reintentarlo desde Notificaciones."
        return resultado

    def _enviar(self, aviso):
        enviado = True

        try:
            self.correo.enviar_moderacion(aviso["destinatario"], aviso["contexto"], aviso["clave"])
        except Exception:
            enviado = False

        self.repo.resultado_envio(aviso["id"], enviado, datetime.now(timezone.utc))
        return enviado

    def cambiar_rol(self, registro, rol, actor):
        if actor.rol != 'administrador': raise PermissionError('Solo un administrador puede cambiar roles.')
        if rol not in {'cliente', 'trabajador', 'administrador'}: raise ValueError('Selecciona un rol válido.')
        resultado = self.repo.cambiar_rol(registro, rol, actor, datetime.now(timezone.utc))
        resultado['mensaje'] = 'Rol actualizado. Las sesiones del usuario se cerraron.' if resultado['cambiado'] else 'El usuario ya tiene ese rol.'
        return resultado

    def tipo_notificacion(self, notificacion_id):
        return self.repo.tipo_notificacion(notificacion_id)

    def reintentar(self, notificacion_id, actor):
        if actor.rol != "administrador":
            raise PermissionError("Solo un administrador puede reenviar avisos de suspensión o baja.")
        
        aviso = self.repo.preparar_reintento(notificacion_id, actor, datetime.now(timezone.utc))
        enviado = self._enviar(aviso)
        return {"enviado": enviado, "mensaje": "Aviso administrativo reenviado." if enviado else "El envío del aviso volvió a fallar."}
