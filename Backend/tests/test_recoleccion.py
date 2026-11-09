import unittest
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import patch

from pwdlib import PasswordHash
from app.adapters.outbound.seguridad.credenciales_recoleccion import CredencialesRecoleccionSeguras
from app.domain.policies.recoleccion_pedido import recoleccion_vigente


# Regresiones de seguridad: identidad, ámbito del pedido y límites temporales.
class CredencialesTests(unittest.TestCase):
    #preparación:
    def setUp(self):
        #construye el servicio con un secreto exclusivo de pruebas
        self.servicio = CredencialesRecoleccionSeguras('secreto-local-de-pruebas-con-mas-de-32-caracteres')
        #genera crendenciales para el pedido 42 
        # sustituye temporalmente el generador de codigo para obtener siempre 00007
        # asi se compruebas ceros iniciales sin depender del azar   
        with patch('app.adapters.outbound.seguridad.credenciales_recoleccion.secrets.randbelow', return_value=7):
            self.datos = self.servicio.generar(42)
        #recupera su contenido
        self.publico = self.servicio.revelar(self.datos['recoleccion_cifrada'], 42)

    def verificar(self, tipo, valor, pedido=42, password_hash=None):
        return self.servicio.verificar(pedido, tipo, valor, self.datos['token_recoleccion_hash'],
            self.datos['codigo_recoleccion_hash'], password_hash)

    #acepta 000007 para su pedido y rechaza otro pedido, formato incompleto o código incorrecto
    def test_codigo_con_ceros_y_ligado_al_pedido(self):
        
        self.assertEqual(self.publico['codigo'], '000007')
        self.assertTrue(self.verificar('codigo', '000007'))
        self.assertFalse(self.verificar('codigo', '000007', pedido=43))
        self.assertFalse(self.verificar('codigo', '7'))
        self.assertFalse(self.verificar('codigo', '000008'))

    def test_token_y_codigo_son_pruebas_distintas(self):
        token = self.publico['contenido_qr'].rsplit(':', 1)[1]
        self.assertTrue(self.verificar('qr', token))
        self.assertFalse(self.verificar('qr', self.publico['codigo']))
        self.assertFalse(self.verificar('codigo', token))
        self.assertFalse(self.verificar('qr', ('a' if token[0] != 'a' else 'b') + token[1:]))

    def test_cifrado_persistente_sin_token_en_texto(self):
        token = self.publico['contenido_qr'].rsplit(':', 1)[1]
        self.assertNotIn(token, self.datos['recoleccion_cifrada'])
        self.assertEqual(self.publico, self.servicio.revelar(self.datos['recoleccion_cifrada'], 42))
        with self.assertRaises(RuntimeError): self.servicio.revelar(self.datos['recoleccion_cifrada'], 43)
        otro = CredencialesRecoleccionSeguras('otro-secreto-local-de-pruebas-con-32-caracteres')
        with self.assertRaises(RuntimeError): otro.revelar(self.datos['recoleccion_cifrada'], 42)

    def test_password_no_se_compara_con_el_codigo(self):
        hash_cliente = PasswordHash.recommended().hash('PasswordCliente123')
        self.assertTrue(self.verificar('password', 'PasswordCliente123', password_hash=hash_cliente))
        self.assertFalse(self.verificar('password', 'PasswordPersonal123', password_hash=hash_cliente))
        self.assertFalse(self.verificar('password', 'PasswordCliente123'))

    def test_cada_pedido_recibe_un_token_nuevo(self):
        otro = self.servicio.generar(42)
        self.assertNotEqual(otro['token_recoleccion_hash'], self.datos['token_recoleccion_hash'])


class VigenciaTests(unittest.TestCase):
    def test_preparacion_prorroga_y_vencimiento_exacto(self):
        ahora = datetime(2026, 11, 7, 12, tzinfo=timezone.utc)
        p = SimpleNamespace(fecha_programada=ahora, listo_en=None, estado_pedido='pendiente',
            entregado_en=None, cancelado_en=None, limite_prorroga=ahora + timedelta(hours=48))
        self.assertFalse(recoleccion_vigente(p, ahora))
        p.estado_pedido = 'listo'
        # Un pedido anterior puede estar listo sin haber guardado la marca temporal.
        self.assertTrue(recoleccion_vigente(p, ahora))
        p.estado_pedido = 'prorroga'
        self.assertFalse(recoleccion_vigente(p, ahora))
        p.listo_en = ahora; p.estado_pedido = 'listo'
        self.assertTrue(recoleccion_vigente(p, ahora))
        p.estado_pedido = 'prorroga'
        self.assertTrue(recoleccion_vigente(p, p.limite_prorroga - timedelta(microseconds=1)))
        self.assertFalse(recoleccion_vigente(p, p.limite_prorroga))
        p.estado_pedido = 'cancelado'
        self.assertFalse(recoleccion_vigente(p, ahora))
        p.estado_pedido = 'finalizado'
        self.assertFalse(recoleccion_vigente(p, ahora))


if __name__ == '__main__': unittest.main()
