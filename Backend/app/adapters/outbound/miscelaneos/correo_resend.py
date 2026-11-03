import os
import resend
from app.domain.ports.miscelaneos.correo_registro import CorreoRegistro


# Adaptador del SDK oficial: los mensajes y el código no se escriben en logs ni en notificaciones.
class CorreoResend(CorreoRegistro):
    def enviar_codigo(self, destinatario, codigo, clave):
        api_key = os.getenv('RESEND_API_KEY')
        remitente = os.getenv('RESEND_FROM_EMAIL')
        destinatario = "danieldrn.02000@gmail.com"  #destinatario
        
        if not api_key or not remitente: raise RuntimeError('Correo no configurado')
        resend.api_key = api_key
        resend.Emails.send({'from':remitente, 'to':[destinatario], 'subject':'Tu código de ElectroFacil',
                            'text':f'Tu código de verificación de ElectroFacil es: {codigo}. Vence en 10 minutos. Si no solicitaste esta cuenta, ignora este correo.'},
                           {'idempotency_key':clave})
