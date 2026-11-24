import os
import unittest
from unittest.mock import patch
from app.adapters.outbound.miscelaneos.correo_resend import CorreoResend, ErrorCorreo, contenido_html


class CorreoFormatoTests(unittest.TestCase):
    def test_codigo_grande_negritas_y_texto_alternativo(self):
        with patch.dict(os.environ,{'RESEND_API_KEY':'clave-qa','RESEND_FROM_EMAIL':'qa@example.test'}), \
             patch('resend.Emails.send',return_value={'id':'correo-qa'}) as enviar:
            CorreoResend().enviar_codigo('cliente@example.test','000123','clave-idempotencia')
        mensaje,opciones=enviar.call_args.args
        self.assertIn('000123',mensaje['text'])
        self.assertIn('<strong',mensaje['html'])
        self.assertIn('font-size:36px',mensaje['html'])
        self.assertIn('font-weight:700',mensaje['html'])
        self.assertIn('>000123</strong>',mensaje['html'])
        self.assertEqual(opciones,{'idempotency_key':'clave-idempotencia'})

    def test_codigo_reembolso_y_escape_de_contenido(self):
        texto='Reembolso #123456.\nCódigo de reembolso: 123456\n<img src=x onerror=alert(1)>'
        with patch.object(CorreoResend,'_enviar') as enviar:
            CorreoResend().enviar_reembolso('cliente@example.test','Aprobado',texto,'reembolso-qa')
        html=enviar.call_args.kwargs['html']
        self.assertIn('Reembolso #123456',html)
        self.assertIn('>123456</strong>',html)
        self.assertNotIn('<img',html)
        self.assertIn('&lt;img',html)

    def test_diagnostica_configuracion_y_no_loguea_credenciales(self):
        with patch.dict(os.environ,{'RESEND_API_KEY':'','RESEND_FROM_EMAIL':''}), \
             self.assertLogs('app.adapters.outbound.miscelaneos.correo_resend',level='ERROR') as logs, \
             self.assertRaises(ErrorCorreo) as error:
            CorreoResend().enviar_pedido('privado@example.test','Asunto','Texto','clave')
        self.assertEqual(error.exception.codigo,'CORREO_CONFIGURACION_INCOMPLETA')
        self.assertIn('RESEND_API_KEY',' '.join(logs.output))
        self.assertNotIn('privado@example.test',' '.join(logs.output))

    def test_error_resend_tiene_http_y_tipo_sin_cuerpo_sensible(self):
        error=RuntimeError('clave-secreta cliente@example.test codigo 000123')
        error.code=403;error.error_type='validation_error'
        with patch.dict(os.environ,{'RESEND_API_KEY':'clave-secreta','RESEND_FROM_EMAIL':'qa@example.test'}), \
             patch('resend.Emails.send',side_effect=error), \
             self.assertLogs('app.adapters.outbound.miscelaneos.correo_resend',level='ERROR') as logs, \
             self.assertRaises(ErrorCorreo) as capturado:
            CorreoResend().enviar_pedido('cliente@example.test','Asunto','Texto','clave')
        detalle=' '.join(logs.output)
        self.assertEqual(capturado.exception.codigo,'RESEND_HTTP_403')
        self.assertIn('validation_error',detalle)
        for privado in ['clave-secreta','cliente@example.test','000123']:self.assertNotIn(privado,detalle)

    def test_no_confirma_envio_si_el_sdk_no_devuelve_id(self):
        with patch.dict(os.environ,{'RESEND_API_KEY':'qa','RESEND_FROM_EMAIL':'qa@example.test'}), \
             patch('resend.Emails.send',return_value={}),self.assertRaises(ErrorCorreo) as error:
            CorreoResend().enviar_pedido('cliente@example.test','Asunto','Texto','clave')
        self.assertEqual(error.exception.codigo,'RESEND_RESPUESTA_INVALIDA')
