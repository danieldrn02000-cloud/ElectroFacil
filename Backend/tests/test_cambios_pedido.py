import unittest
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

from app.domain.policies.cambios_pedido import validar_reprogramacion
from app.domain.policies.pedido_programado import validar_fecha
from app.domain.policies.horarios_recoleccion import ZONA


class ReprogramacionTests(unittest.TestCase):
    def setUp(self):
        self.ahora = datetime(2026, 11, 9, 11, 0, tzinfo=ZONA)
        self.pedido = SimpleNamespace(estado_pedido='listo', entregado_en=None,
            cancelado_en=None, fecha_programada=self.ahora,
            limite_prorroga=self.ahora + timedelta(hours=48))

    def test_rechaza_el_limite_exacto_aunque_el_revisor_no_haya_cambiado_estado(self):
        validar_reprogramacion(self.pedido, self.pedido.limite_prorroga - timedelta(microseconds=1))
        with self.assertRaises(ValueError):
            validar_reprogramacion(self.pedido, self.pedido.limite_prorroga)

    def test_un_estado_antiguo_no_autoriza_cambiar_un_pedido_ya_entregado(self):
        self.pedido.entregado_en = self.ahora
        with self.assertRaises(ValueError): validar_reprogramacion(self.pedido, self.ahora)
        self.pedido.entregado_en = None
        self.pedido.cancelado_en = self.ahora
        with self.assertRaises(ValueError): validar_reprogramacion(self.pedido, self.ahora)

    def test_reprograma_prorroga_vigente_pero_no_ventas_directas(self):
        self.pedido.estado_pedido = 'prorroga'
        validar_reprogramacion(self.pedido, self.ahora)
        with self.assertRaises(ValueError): validar_reprogramacion(self.pedido, self.pedido.limite_prorroga)
        self.pedido.estado_pedido = 'pendiente'
        self.pedido.fecha_programada = None
        with self.assertRaises(ValueError): validar_reprogramacion(self.pedido, self.ahora)

    def test_agenda_reutilizada_requiere_mas_de_diez_minutos_y_horario_local(self):
        with self.assertRaises(ValueError): validar_fecha(self.ahora + timedelta(minutes=10), self.ahora)
        esperado = self.ahora + timedelta(minutes=20)
        self.assertEqual(validar_fecha(esperado.astimezone(timezone.utc), self.ahora), esperado)
        for fecha in [self.ahora.replace(hour=17), self.ahora.replace(minute=21),
                      self.ahora + timedelta(days=5), self.ahora + timedelta(days=15)]:
            with self.subTest(fecha=fecha), self.assertRaises(ValueError): validar_fecha(fecha, self.ahora)


if __name__ == '__main__': unittest.main()
