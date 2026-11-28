import unittest
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from zoneinfo import ZoneInfo
from app.domain.policies.plazos_recoleccion import limites_pedido_listo, limites_recoleccion
from app.domain.policies.formato_fecha import formatear_fecha
from app.domain.policies.vencimiento_pedido import estado_por_vencimiento

ZONA = ZoneInfo('America/Mexico_City')


class PlazosTests(unittest.TestCase):
    def test_viernes_17_retiro_lunes_prorroga_martes(self):
        base = datetime(2026, 11, 13, 17, tzinfo=ZONA)
        self.assertEqual(limites_recoleccion(base), (
            datetime(2026, 11, 16, 17, tzinfo=ZONA), datetime(2026, 11, 17, 17, tzinfo=ZONA)))

    def test_retiro_viernes_prorroga_lunes(self):
        base = datetime(2026, 11, 12, 8, tzinfo=ZONA)
        self.assertEqual(limites_recoleccion(base), (
            datetime(2026, 11, 13, 8, tzinfo=ZONA), datetime(2026, 11, 16, 8, tzinfo=ZONA)))

    def test_usa_viernes_local_aunque_en_utc_ya_sea_sabado(self):
        base = datetime(2026, 11, 14, 2, tzinfo=timezone.utc)
        self.assertEqual(limites_recoleccion(base)[0], datetime(2026, 11, 16, 20, tzinfo=ZONA))

    def test_dias_normales_conservan_hora_y_minuto(self):
        base = datetime(2026, 11, 9, 11, 30, tzinfo=ZONA)
        self.assertEqual(limites_recoleccion(base), (
            datetime(2026, 11, 10, 11, 30, tzinfo=ZONA), datetime(2026, 11, 11, 11, 30, tzinfo=ZONA)))

    def test_formato_fecha_local_con_dia(self):
        self.assertEqual(formatear_fecha(datetime(2026, 11, 14, 2, tzinfo=timezone.utc)), 'Vie. 13/11/2026 20:00')

    def test_demostracion_cuenta_24_y_48_horas_corridas_desde_listo(self):
        listo = datetime(2026, 11, 27, 18, 3, tzinfo=ZONA)
        programada = datetime(2026, 11, 30, 12, tzinfo=ZONA)
        retiro, prorroga = limites_pedido_listo(listo.astimezone(timezone.utc), programada)
        self.assertEqual(retiro, datetime(2026, 11, 28, 18, 3, tzinfo=ZONA))
        self.assertEqual(prorroga, datetime(2026, 11, 29, 18, 3, tzinfo=ZONA))
        pedido = SimpleNamespace(estado_pedido='listo', fecha_programada=programada,
            limite_retiro=retiro, limite_prorroga=prorroga, entregado_en=None, cancelado_en=None)
        self.assertIsNone(estado_por_vencimiento(pedido, retiro - timedelta(seconds=1)))
        self.assertEqual(estado_por_vencimiento(pedido, retiro), 'prorroga')
        pedido.estado_pedido = 'prorroga'
        self.assertIsNone(estado_por_vencimiento(pedido, prorroga - timedelta(seconds=1)))
        self.assertEqual(estado_por_vencimiento(pedido, prorroga), 'cancelado')

    def test_demostracion_incluye_domingo_y_termina_el_lunes_a_medianoche(self):
        anterior = datetime(2026, 11, 27, 17, 59, tzinfo=ZONA)
        domingo = datetime(2026, 11, 29, 23, 59, tzinfo=ZONA)
        lunes = datetime(2026, 11, 30, 0, tzinfo=ZONA)
        programada = datetime(2026, 11, 30, 10, tzinfo=ZONA)
        self.assertEqual(limites_pedido_listo(anterior, programada), limites_recoleccion(programada))
        self.assertEqual(limites_pedido_listo(domingo, programada)[1], domingo + timedelta(hours=48))
        self.assertEqual(limites_pedido_listo(lunes, programada), limites_recoleccion(programada))
