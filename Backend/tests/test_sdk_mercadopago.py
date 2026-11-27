import json
import os
import unittest
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import Mock, patch
import mercadopago
from mercadopago.http.http_client import HttpClient
from mercadopago.errors.exceptions import MPConnectionError
from app.adapters.outbound.pagos.mercado_pago import MercadoPago
from app.domain.policies.error_checkout import ErrorCheckout

# SDK real con transporte simulado: verificar contrato, timeouts y ocultación de datos sensibles.
class SDKTests(unittest.TestCase):
    def setUp(self):
        self.http=Mock(spec=HttpClient)
        self.adaptador=MercadoPago(mercadopago.SDK('token-secreto-qa',http_client=self.http))

    @patch.dict(os.environ,{'MP_FRONTEND_URL':'https://qa.usw3.devtunnels.ms','MP_WEBHOOK_URL':'https://qa.usw3.devtunnels.ms/checkout/webhook'})
    def test_preferencia_usa_sdk_clave_estable_y_sin_reintentos(self):
        self.http.post.return_value={'status':201,'response':{'id':'qa','init_point':'https://www.mercadopago.com.mx/checkout/v1/qa'}}
        intento=SimpleNamespace(id='intento-qa',total=Decimal('25.00'),items=[{'producto_id':1,'nombre':'QA','precio':'12.50','cantidad':2}])
        resultado=self.adaptador.crear(intento,'comprador@example.test')
        self.assertEqual(resultado['id'],'qa')
        llamada=self.http.post.call_args.kwargs
        self.assertEqual(llamada['url'],'https://api.mercadopago.com/checkout/preferences')
        self.assertEqual(llamada['timeout'],20.0)
        self.assertEqual(llamada['maxretries'],0)
        self.assertEqual(llamada['headers']['x-idempotency-key'],'intento-qa')
        self.assertEqual(len(json.loads(llamada['data'])['items']), 1)

    @patch.dict(os.environ,{'MP_FRONTEND_URL':'https://qa.usw3.devtunnels.ms','MP_WEBHOOK_URL':'https://qa.usw3.devtunnels.ms/checkout/webhook'})
    def test_preferencia_incluye_la_comision_reservada_como_concepto_separado(self):
        self.http.post.return_value={'status':201,'response':{'id':'qa','init_point':'https://www.mercadopago.com.mx/checkout/v1/qa'}}
        intento = SimpleNamespace(id='intento-qa', total=Decimal('14.35'),
            items=[{'producto_id':1,'nombre':'QA','precio':'5.00','cantidad':2}])
        self.adaptador.crear(intento, 'comprador@example.test')

        items = json.loads(self.http.post.call_args.kwargs['data'])['items']
        self.assertEqual(items[0]['unit_price'], 5)
        self.assertEqual(items[1]['title'], 'Comisión de Mercado Pago')
        self.assertEqual(Decimal(str(items[1]['unit_price'])), Decimal('4.35'))
        self.assertEqual(sum(Decimal(str(i['unit_price'])) * i['quantity'] for i in items), intento.total)
        self.assertEqual(len(intento.items), 1)

    def test_busqueda_y_consulta_usan_recursos_del_sdk(self):
        self.http.get.return_value={'status':200,'response':{'results':[{'id':42,'status':'approved'}]}}
        self.assertEqual(self.adaptador.pagos('intento')[0]['id'],42)
        self.assertEqual(self.http.get.call_args.kwargs['params']['external_reference'],'intento')
        self.http.get.return_value={'status':200,'response':{'id':42,'status':'approved'}}
        self.assertEqual(self.adaptador.pago(42)['status'],'approved')
        self.assertTrue(self.http.get.call_args.kwargs['url'].endswith('/v1/payments/42'))

    def test_error_http_sin_excepcion_genera_diagnostico_filtrado(self):
        self.http.get.return_value={'status':400,'response':{'error':'bad_request','message':'Bearer token-secreto-qa comprador@example.test',
            'cause':[{'code':2067,'description':'tarjeta 4111111111111111'}]}}
        with self.assertLogs('electrofacil.checkout',level='ERROR') as logs:
            with self.assertRaises(ErrorCheckout) as capturado:self.adaptador.pago(42)
        datos=capturado.exception.diagnostico
        self.assertEqual(datos['http_status'],400);self.assertEqual(datos['causas'],['2067'])
        texto=json.dumps(datos)+' '.join(logs.output)
        for secreto in ['token-secreto-qa','comprador@example.test','4111111111111111']:self.assertNotIn(secreto,texto)

    def test_timeout_del_sdk_no_refleja_el_error_crudo(self):
        self.http.get.side_effect=MPConnectionError(RuntimeError('https://privado?token=token-secreto-qa'))
        with self.assertLogs('electrofacil.checkout',level='ERROR') as logs:
            with self.assertRaises(ErrorCheckout) as capturado:self.adaptador.pago(42)
        self.assertEqual(capturado.exception.diagnostico['codigo'],'MP_CONNECTION_ERROR')
        self.assertNotIn('token-secreto-qa',' '.join(logs.output))

    def test_respuesta_invalida_no_se_confunde_con_una_busqueda_vacia(self):
        self.http.get.return_value={'status':200,'response':{}}
        with self.assertLogs('electrofacil.checkout',level='ERROR'):
            with self.assertRaises(ErrorCheckout) as capturado:self.adaptador.pagos('intento')
        self.assertEqual(capturado.exception.diagnostico['codigo'],'MP_INVALID_SEARCH')

    def test_cerrar_preferencia_exige_confirmacion_remota(self):
        from datetime import datetime,timedelta,timezone
        self.http.put.return_value={'status':200,'response':{'id':'pref'}}
        self.http.get.return_value={'status':200,'response':{'external_reference':'intento','expires':True,'expiration_date_to':(datetime.now(timezone.utc)-timedelta(seconds=5)).isoformat()}}
        self.adaptador.expirar_preferencia('pref','intento')
        self.assertTrue(self.http.put.call_args.kwargs['url'].endswith('/checkout/preferences/pref'))
        self.http.get.return_value={'status':200,'response':{'external_reference':'intento','expires':False,'expiration_date_to':None}}
        with self.assertLogs('electrofacil.checkout',level='ERROR'),self.assertRaises(ErrorCheckout):self.adaptador.expirar_preferencia('pref','intento')

    def test_cancelar_pago_verifica_estado_por_id(self):
        self.http.put.return_value={'status':200,'response':{'status':'cancelled'}}
        self.http.get.return_value={'status':200,'response':{'id':42,'status':'cancelled'}}
        self.assertEqual(self.adaptador.cancelar_pago(42,'cancelar-qa')['status'],'cancelled')
        self.assertEqual(self.http.put.call_args.kwargs['headers']['x-idempotency-key'],'cancelar-qa')

    def test_paginacion_incompleta_no_autoriza_cancelar(self):
        self.http.get.return_value={'status':200,'response':{'results':[],'paging':{'total':1}}}
        with self.assertLogs('electrofacil.checkout',level='ERROR'),self.assertRaises(ErrorCheckout):self.adaptador.pagos_cancelacion('intento')
