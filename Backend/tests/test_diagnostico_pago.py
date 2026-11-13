import os
import unittest
from decimal import Decimal
from unittest.mock import Mock
from contextlib import nullcontext
os.environ.setdefault('DATABASE_URL','sqlite://')
from app.domain.policies.pago_checkout import validar_pago, DiscrepanciaPago
from app.adapters.outbound.pagos.diagnostico import fallo, discrepancia
from app.adapters.inbound.api.routes.pago.checkout_router import ejecutar
from fastapi import HTTPException

# Diagnóstico preciso y política HTTP coherente para consulta, webhook y cancelación.
class DiagnosticosTests(unittest.TestCase):
    def setUp(self):
        self.pago={'live_mode':False,'external_reference':'c9bdab4a-8001-4c67-9543-a3a173ef1ac1','collector_id':123,'currency_id':'MXN','transaction_amount':24}
    def test_identifica_cada_campo_y_sus_valores(self):
        casos=[('live_mode',True,'MP_LIVE_MODE_MISMATCH'),('collector_id',456,'MP_COLLECTOR_MISMATCH'),
          ('currency_id','USD','MP_CURRENCY_MISMATCH'),('transaction_amount',25,'MP_AMOUNT_MISMATCH'),
          ('external_reference','c9bdab4a-8001-4c67-9543-a3a173ef1ac2','MP_REFERENCE_MISMATCH')]
        for campo,valor,codigo in casos:
            with self.subTest(campo=campo):
                with self.assertRaises(DiscrepanciaPago) as error:
                    validar_pago({**self.pago,campo:valor},self.pago['external_reference'],Decimal('24'),'123')
                self.assertEqual(error.exception.codigo,codigo)
                self.assertEqual(error.exception.diferencias[0]['campo'],campo)
                self.assertIsNotNone(error.exception.diferencias[0]['recibido'])
    def test_reporta_todas_las_diferencias_sin_copiar_valores_arbitrarios(self):
        with self.assertRaises(DiscrepanciaPago) as error:
            validar_pago({**self.pago,'live_mode':True,'collector_id':999,'transaction_amount':'token-privado'},self.pago['external_reference'],Decimal('24'),'123')
        self.assertEqual(len(error.exception.diferencias),3)
        self.assertNotIn('token-privado',str(error.exception.diferencias))
    def test_mismo_error_financiero_devuelve_409_en_ambas_rutas(self):
        error=DiscrepanciaPago([{'campo':'live_mode','codigo':'MP_LIVE_MODE_MISMATCH','esperado':False,'recibido':True}])
        with self.assertLogs('electrofacil.checkout',level='ERROR'):adaptado=discrepancia(error)
        for causa in [error,adaptado]:
            db=Mock()
            def operacion():raise causa
            with self.assertLogs('electrofacil.checkout',level='ERROR') if causa is error else nullcontext():
                with self.assertRaises(HTTPException) as capturado:ejecutar(db,operacion)
            self.assertEqual(capturado.exception.status_code,409)
            self.assertFalse(capturado.exception.detail['diagnostico']['reintentable'])
            db.rollback.assert_called_once()
    def test_clasifica_errores_temporales_y_permanentes(self):
        for codigo,estado,http,reintento in [('MP_TIMEOUT',None,504,True),('MP_CONNECTION_ERROR',None,503,True),
          ('MP_API_ERROR',429,429,True),('MP_API_ERROR',500,502,True),('MP_API_ERROR',401,502,False),
          ('MP_API_ERROR',400,502,False),('CHECKOUT_CONFIGURATION',None,500,False)]:
            with self.subTest(codigo=codigo,estado=estado),self.assertLogs('electrofacil.checkout',level='ERROR'):
                error=fallo(codigo,'consultar_pago','Mensaje público',estado=estado)
                self.assertEqual(error.http_status,http);self.assertEqual(error.reintentable,reintento)
