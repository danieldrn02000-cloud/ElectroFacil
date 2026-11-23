import os
import resend
from app.domain.ports.miscelaneos.correo_registro import CorreoRegistro
from app.domain.ports.miscelaneos.correo_moderacion import CorreoModeracion
from html import escape

# Adaptador del SDK oficial: los mensajes y el código no se escriben en logs.
class CorreoResend(CorreoRegistro, CorreoModeracion):
    def enviar_codigo(self, destinatario, codigo, clave, proposito="registro"):
        asuntos = {"registro": "Verifica tu cuenta de ElectroFacil", 
                    "alta_usuario": "Autoriza el alta de un usuario en ElectroFacil", 
                    "recuperar_password": "Recupera tu contraseña de ElectroFacil"}
        instrucciones = {"registro": "verificar tu cuenta",
                            "alta_usuario": "autorizar la creación de un nuevo usuario", 
                            "recuperar_password": "restablecer tu contraseña"}
        
        self._enviar(destinatario, asuntos[proposito],
                    f'Para {instrucciones[proposito]}, tu código de ElectroFacil es: {codigo}. \nVence en 10 minutos.\n'
                    f'Escribe este código en la pagina de ElectroFacil, no lo compartas con nadie\n\n'
                    f'Gracias, el equipo de ElectroFacil te agradece por usar nuestro sitio web!', clave)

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
        self._enviar(destinatario, asunto, texto, clave)

    def _enviar(self, destinatario, asunto, texto, clave, responder_a=None, *, html=None):
        api_key = os.getenv("RESEND_API_KEY")
        remitente = os.getenv("RESEND_FROM_EMAIL")

        if not api_key or not remitente:
            raise RuntimeError("Correo no configurado")
        
        resend.api_key = api_key
        mensaje = {"from": remitente, "to": [destinatario], "subject": asunto, "text": texto}

        if html:
            mensaje["html"] = html
            
        if responder_a:
            mensaje["reply_to"] = responder_a
        resend.Emails.send(mensaje, {"idempotency_key": clave})
