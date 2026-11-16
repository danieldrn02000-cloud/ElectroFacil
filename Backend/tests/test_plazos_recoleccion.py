import unittest
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from app.domain.policies.plazos_recoleccion import limites_recoleccion
from app.domain.policies.formato_fecha import formatear_fecha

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
        self.assertEqual(formatear_fecha(datetime(2026, 11, 14, 2, tzinfo=timezone.utc)), 'vie. 13/11/2026 20:00')
