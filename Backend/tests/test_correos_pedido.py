import unittest
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from app.domain.policies.correos_pedido import avisos_correo

# Regresiones de plazos e invalidación de avisos antiguos.
class CorreosPedidoTests(unittest.TestCase):
    def setUp(self):
        self.inicio = datetime(2026,11,10,16,tzinfo=timezone.utc)
        self.p = SimpleNamespace(listo_en=self.inicio, limite_retiro=self.inicio+timedelta(hours=24),
            limite_prorroga=self.inicio+timedelta(hours=48), estado_pedido='listo', entregado_en=None, cancelado_en=None)

    def test_cortes_exactos_y_recuperacion_sin_correo_obsoleto(self):
        for horas,tipo in [(0,'listo'),(1,'hora'),(24,'prorroga'),(46,'final')]:
            self.assertEqual(avisos_correo(self.p,self.inicio+timedelta(hours=horas))[0][0],tipo)
        self.assertEqual(avisos_correo(self.p,self.inicio+timedelta(hours=48)),[])
        self.assertEqual(avisos_correo(self.p,self.inicio+timedelta(minutes=59))[0][0],'listo')

    def test_entrega_cancelacion_y_reprogramacion_suprimen_correo(self):
        for campo,valor in [('entregado_en',self.inicio),('cancelado_en',self.inicio),('listo_en',None)]:
            anterior=getattr(self.p,campo);setattr(self.p,campo,valor)
            self.assertEqual(avisos_correo(self.p,self.inicio),[])
            setattr(self.p,campo,anterior)

    def test_no_anuncia_prorroga_antes_del_limite_real(self):
        self.p.limite_retiro += timedelta(hours=6)
        self.assertEqual(avisos_correo(self.p,self.inicio+timedelta(hours=24))[0][0],'hora')
        self.assertEqual(avisos_correo(self.p,self.inicio+timedelta(hours=30))[0][0],'prorroga')
