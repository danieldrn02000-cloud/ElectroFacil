import unittest
from datetime import date, datetime, timezone
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import Mock
from app.domain.policies.informe_semanal import periodo_semanal, variacion, construir_informe
from app.application.use_cases.miscelaneos.informes_UC.ConsultarSemanal import ConsultarSemanal


class InformeSemanalTests(unittest.TestCase):
    def test_semana_actual_se_calcula_en_mexico_y_empieza_lunes(self):
        # Aún es domingo en México, aunque UTC ya es lunes.
        p=periodo_semanal(ahora=datetime(2026,11,23,3,tzinfo=timezone.utc))
        self.assertEqual((p.inicio,p.fin),(date(2026,11,16),date(2026,11,22)))
        self.assertEqual(p.desde,datetime(2026,11,16,6,tzinfo=timezone.utc))
        self.assertTrue(p.en_curso)

    def test_fecha_intermedia_se_normaliza_y_cruza_anio(self):
        p=periodo_semanal(date(2026,1,1),datetime(2026,11,23,tzinfo=timezone.utc))
        self.assertEqual((p.inicio,p.fin),(date(2025,12,29),date(2026,1,4)))
        self.assertFalse(p.en_curso)
        self.assertEqual(p.hasta,datetime(2026,1,5,6,tzinfo=timezone.utc))

    def test_no_acepta_semana_futura(self):
        with self.assertRaises(ValueError):periodo_semanal(date(2026,12,1),datetime(2026,11,23,tzinfo=timezone.utc))

    def test_comparacion_sin_division_por_cero(self):
        self.assertIsNone(variacion(3,0))
        self.assertEqual(variacion(0,0),0)
        self.assertEqual(variacion(0,4),-100)
        self.assertEqual(variacion(6,4),50)
        self.assertEqual(variacion(1,3),-66.7)

    def test_permisos_antes_de_consultar_bd(self):
        repo=Mock()
        with self.assertRaises(PermissionError):ConsultarSemanal(repo).ejecutar(SimpleNamespace(rol='cliente'))
        repo.obtener.assert_not_called()

    def test_semana_sin_datos_conserva_siete_dias_y_totales_cero(self):
        p=periodo_semanal(date(2026,11,16),datetime(2026,11,24,tzinfo=timezone.utc))
        datos={'series':{k:[] for k in ['entregados','realizados','cancelados']},'categorias':[],'hora_pico':None}
        informe=construir_informe(p,datos)
        self.assertEqual(len(informe['dias']),7)
        self.assertEqual([d['laborable'] for d in informe['dias']],[True]*5+[False]*2)
        self.assertEqual(informe['resumen']['ingresos'],'0.00')
        self.assertEqual(informe['resumen']['ticket_promedio'],'0.00')
        self.assertEqual(informe['hallazgos']['dias_mas_ventas'],[])

    def test_comparacion_no_multiplica_ingresos_y_conserva_entregas_fin_de_semana(self):
        p=periodo_semanal(date(2026,11,16),datetime(2026,11,24,tzinfo=timezone.utc))
        datos={'series':{'entregados':[
            {'fecha':date(2026,11,9),'cantidad':2,'importe':Decimal('20')},
            {'fecha':date(2026,11,16),'cantidad':2,'importe':Decimal('30.50')},
            {'fecha':date(2026,11,21),'cantidad':2,'importe':Decimal('40.50')}],
            'realizados':[],'cancelados':[]},'categorias':[],'hora_pico':None}
        informe=construir_informe(p,datos)
        self.assertEqual(informe['resumen']['ingresos'],'71.00')
        self.assertEqual(informe['resumen']['ticket_promedio'],'17.75')
        self.assertEqual(informe['comparacion']['entregados'],100)
        self.assertEqual(informe['hallazgos']['entregas_fin_semana'],2)
        self.assertEqual(informe['hallazgos']['dias_mas_ventas'],['Lun.','Sab.'])


class AccesoInformeTests(unittest.TestCase):
    def test_api_rechaza_cliente_antes_de_consultar_el_informe(self):
        import test_cancelacion_checkout
        from fastapi import FastAPI
        from cliente_asgi import ClienteASGI
        from app.adapters.inbound.api.dependencias.sesion import requerir_sesion
        from app.adapters.inbound.api.routes.miscelaneos import informes_router as api
        app=FastAPI();app.include_router(api.router)
        app.dependency_overrides[requerir_sesion]=lambda:SimpleNamespace(rol='cliente')
        base=Mock()
        app.dependency_overrides[api.get_db]=base
        r=ClienteASGI(app).get('/informes/semanal')
        self.assertEqual(r.status_code,403)
        base.assert_not_called()
