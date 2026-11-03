import os
import resend
from app.domain.ports.miscelaneos.correo_registro import CorreoRegistro


# Adaptador del SDK oficial: los mensajes y el código no se escriben en logs ni en notificaciones.
class CorreoResend(CorreoRegistro):
    def enviar_codigo(self, destinatario, codigo, clave, proposito="registro"):
        api_key = os.getenv('RESEND_API_KEY')
        remitente = os.getenv('RESEND_FROM_EMAIL')
        
        if not api_key or not remitente: raise RuntimeError('Correo no configurado')
        resend.api_key = api_key
        asuntos = {"registro": "Verifica tu cuenta de ElectroFacil", "alta_usuario": "Autoriza el alta de un usuario en ElectroFacil", "recuperar_password": "Recupera tu contraseña de ElectroFacil"}
        instrucciones = {"registro": "verificar tu cuenta", "alta_usuario": "autorizar la creación de un nuevo usuario", "recuperar_password": "restablecer tu contraseña"}
        resend.Emails.send({'from':remitente, 'to':[destinatario],
                            'subject':asuntos[proposito],
                            'text':f'Para {instrucciones[proposito]}, tu código de ElectroFacil es: {codigo}. Vence en 10 minutos. Si no solicitaste esta operación, ignora este correo.'},
                           {'idempotency_key':clave})
