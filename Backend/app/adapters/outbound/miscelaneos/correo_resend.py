import os
import resend
import logging
import re
from app.domain.ports.miscelaneos.correo_registro import CorreoRegistro
from app.domain.ports.miscelaneos.correo_moderacion import CorreoModeracion
from html import escape

logger = logging.getLogger(__name__)


class ErrorCorreo(RuntimeError):
    def __init__(self, codigo):
        super().__init__('No se pudo enviar el correo. Revisa la configuración o inténtalo más tarde.')
        self.codigo = codigo


def contenido_html(texto, codigo=None):
    seguro = escape(texto).replace('\n', '<br>')
    if codigo:
        destacado = (f'<strong style="display:block;font-size:36px;line-height:1.4;font-weight:700;'
                     f'letter-spacing:6px;margin:16px 0;color:#223f50;">{escape(str(codigo))}</strong>')
        antes, coincidencia, despues = seguro.rpartition(escape(str(codigo)))
        if coincidencia: seguro = antes + destacado + despues
    return f'<div style="font-family:Arial,sans-serif;font-size:16px;line-height:1.6;">{seguro}</div>'

# Adaptador del SDK oficial: los mensajes y el código no se escriben en logs.
class CorreoResend(CorreoRegistro, CorreoModeracion):
    def enviar_codigo(self, destinatario, codigo, clave, proposito="registro"):
        asuntos = {"registro": "Verifica tu cuenta de ElectroFacil", 
                    "alta_usuario": "Autoriza el alta de un usuario en ElectroFacil", 
                    "recuperar_password": "Recupera tu contraseña de ElectroFacil"}
        instrucciones = {"registro": "verificar tu cuenta",
                            "alta_usuario": "autorizar la creación de un nuevo usuario", 
                            "recuperar_password": "restablecer tu contraseña"}
        
        texto = (f'Para {instrucciones[proposito]}, tu código de ElectroFacil es: {codigo}. \nVence en 10 minutos.\n'
                    f'Escribe este código en la pagina de ElectroFacil, no lo compartas con nadie\n\n'
                    f'Gracias, el equipo de ElectroFacil te agradece por usar nuestro sitio web!')
        self._enviar(destinatario, asuntos[proposito], texto, clave, html=contenido_html(texto, codigo))

    # El contacto de respuesta procede del administrador autenticado, nunca del formulario.
    def enviar_moderacion(self, destinatario, contexto, clave):
        if contexto["accion"] == "suspender":
            asunto = "Suspensión de tu cuenta de ElectroFacil"
            decision = f"suspenderte por {contexto['dias']} día(s), por lo que no podrás iniciar sesión durante ese periodo"

        else:
            asunto = "Baja de tu cuenta de ElectroFacil"
            decision = "dar de baja tu cuenta, por lo que no podrás iniciar sesión de manera permanente, salvo que un administrador anule la baja"
        texto = (f"Hemos detectado comportamientos inusuales/impropios en tu cuenta, por lo que un administrador tomó la decisión de {decision}.\n\n"
                    f"Motivo: {contexto['motivo']}\n\n"
                    f"Si consideras que es un error, envía un correo a {contexto['correo_admin']}.")
        self._enviar(destinatario, asunto, texto, clave, contexto["correo_admin"])

    # Mensajes de pedido sin códigos ni credenciales en el contenido.
    def enviar_pedido(self, destinatario, asunto, texto, clave):
        self._enviar(destinatario, asunto, texto, clave)

    # Una decisión puede reintentarse sin volver a aprobar ni registrar otro efectivo.
    def enviar_reembolso(self, destinatario, asunto, texto, clave):
        codigo = re.search(r'Código de reembolso:\s*(\d{6})\b', texto)
        self._enviar(destinatario, asunto, texto, clave, html=contenido_html(texto, codigo.group(1) if codigo else None))

    def _enviar(self, destinatario, asunto, texto, clave, responder_a=None, *, html=None):
        api_key = os.getenv("RESEND_API_KEY")
        remitente = os.getenv("RESEND_FROM_EMAIL")

        if not api_key or not remitente:
            faltan = [nombre for nombre, valor in [('RESEND_API_KEY', api_key), ('RESEND_FROM_EMAIL', remitente)] if not valor]
            logger.error('Correo sin configuración: faltan=%s', ','.join(faltan))
            raise ErrorCorreo('CORREO_CONFIGURACION_INCOMPLETA')
        
        resend.api_key = api_key
        mensaje = {"from": remitente, "to": [destinatario], "subject": asunto, "text": texto}

        if html:
            mensaje["html"] = html
            
        if responder_a:
            mensaje["reply_to"] = responder_a
        try:
            resultado = resend.Emails.send(mensaje, {"idempotency_key": clave})
        except Exception as error:
            estado = str(getattr(error, 'code', ''))
            estado = int(estado) if estado.isdigit() else None
            tipo = str(getattr(error, 'error_type', type(error).__name__))
            tipo = tipo if re.fullmatch(r'[A-Za-z_]{1,64}', tipo) else type(error).__name__
            codigo = f'RESEND_HTTP_{estado}' if estado else 'RESEND_CONEXION'
            logger.error('Envío rechazado: codigo=%s estado_http=%s tipo=%s', codigo, estado, tipo)
            raise ErrorCorreo(codigo) from None
        if not isinstance(resultado, dict) or not resultado.get('id'):
            logger.error('Envío sin confirmación: codigo=RESEND_RESPUESTA_INVALIDA')
            raise ErrorCorreo('RESEND_RESPUESTA_INVALIDA')
