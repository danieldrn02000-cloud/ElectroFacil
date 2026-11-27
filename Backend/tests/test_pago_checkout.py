import unittest
from decimal import Decimal
from app.domain.policies.pago_checkout import comision_mercado_pago, validar_pago

# Cobros de otra cuenta, moneda, referencia o ambiente no deben producir pedidos.
class ValidacionPagoTests(unittest.TestCase):
    def test_comision_se_redondea_a_centavos_sobre_el_subtotal(self):
        for subtotal, comision in [('10.00', '4.35'), ('15.00', '4.53'), ('1000.00', '39.00')]:
            with self.subTest(subtotal=subtotal):
                self.assertEqual(comision_mercado_pago(Decimal(subtotal)), Decimal(comision))

    def test_acepta_solo_importe_y_receptor_esperados(self):
        correcto={'live_mode':False,'external_reference':'intento','collector_id':123,'currency_id':'MXN','transaction_amount':24.50}
        validar_pago(correcto,'intento',Decimal('24.50'),'123')
        for campo,valor in [('live_mode',True),('external_reference','otro'),('collector_id',999),('currency_id','USD'),('transaction_amount',24.49)]:
            with self.subTest(campo=campo),self.assertRaises(ValueError):
                validar_pago({**correcto,campo:valor},'intento',Decimal('24.50'),'123')


class FirmaWebhookTests(unittest.TestCase):
    def test_rechaza_manifiestos_alterados_y_replays_vencidos(self):
        import hashlib, hmac
        from app.domain.policies.pago_checkout import firma_valida
        ts=1800000000
        firma=hmac.new(b'secreto',f'id:123;request-id:req;ts:{ts};'.encode(),hashlib.sha256).hexdigest()
        cabecera=f'ts={ts}, v1={firma}'
        self.assertTrue(firma_valida('123','req',cabecera,'secreto',ts))
        for id,rid,secreto,ahora in [('124','req','secreto',ts),('123','otro','secreto',ts),('123','req','otro',ts),('123','req','secreto',ts+301)]:
            self.assertFalse(firma_valida(id,rid,cabecera,secreto,ahora))
