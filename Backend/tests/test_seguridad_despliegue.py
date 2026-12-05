"""Contratos de la API publicada, sin pagos ni correos reales."""
import os
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch
os.environ.setdefault('DATABASE_URL','sqlite:///:memory:')
os.environ.setdefault('CORS_ORIGINS','https://electrofacil.test')
from fastapi import FastAPI, Response
from starlette.applications import Starlette
from starlette.routing import Mount
from cliente_asgi import ClienteASGI
from app.adapters.inbound.api.seguridad_origen import ComprobarOrigen, origenes_permitidos
from app.infrastructure.database.url_conexion import normalizar_url_conexion
ORIGEN='https://electrofacil.test'

class OrigenTests(unittest.TestCase):
    def setUp(self):
        api=FastAPI();self.escrituras=Mock(return_value=None)
        def operacion():
            self.escrituras()
            return {'ok':True}
        api.add_api_route('/operacion',operacion,methods=['POST','PUT','PATCH','DELETE'])
        api.add_api_route('/checkout/webhook',lambda:{'paso':'firma'},methods=['POST'])
        api.add_middleware(ComprobarOrigen,permitidos=[ORIGEN])
        self.cliente=ClienteASGI(api)
        self.montado=ClienteASGI(Starlette(routes=[Mount('/api',api)]))

    def test_escrituras_rechazadas_sin_origen_y_desde_sitios_ajenos(self):
        for metodo in ['POST','PUT','PATCH','DELETE']:
            for origen in [None,'null','https://otro.test',ORIGEN+'.evil.test',ORIGEN+'/ruta',ORIGEN+':puerto']:
                r=self.cliente.request(metodo,'/operacion',headers={'Origin':origen} if origen else {})
                self.assertEqual(r.status_code,403)
        self.escrituras.assert_not_called()

    def test_origen_permitido_llega_a_la_operacion(self):
        self.assertEqual(self.cliente.request('POST','/operacion',headers={'Origin':ORIGEN}).status_code,200)
        self.escrituras.assert_called_once()

    def test_unica_excepcion_es_post_del_webhook_incluso_montado(self):
        for cliente,prefijo in [(self.cliente,''),(self.montado,'/api')]:
            self.assertEqual(cliente.request('POST',prefijo+'/checkout/webhook').json(),{'paso':'firma'})
            self.assertEqual(cliente.request('PATCH',prefijo+'/checkout/webhook').status_code,403)
            self.assertEqual(cliente.request('POST',prefijo+'/operacion').status_code,403)

    def test_configuracion_explicita_y_normalizada(self):
        self.assertEqual(origenes_permitidos(' HTTPS://ElectroFacil.test:443/,https://electrofacil.test '),[ORIGEN])
        for valor in ['', '*','null','https://*.test','https://sitio.test/ruta','https://u:p@sitio.test']:
            with self.assertRaises(RuntimeError):origenes_permitidos(valor)

class ApiPublicadaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from app.main import app
        cls.app=app;cls.cliente=ClienteASGI(app)
        cls.origen=app.user_middleware[0].kwargs['allow_origins'][0]

    def test_cruds_historicos_no_estan_publicados(self):
        for ruta in ['/usuarios/','/usuarios/123','/sesiones_usuarios/','/sesiones_usuarios/1',
                     '/sesiones_usuarios/buscar/usuario_registro/123','/pago_virtual/','/evento_pago/',
                     '/carrito/','/itemCarrito/','/movimiento_inventario/','/orden_pedido/',
                     '/detalle_pedido/','/historial_pedido/','/franja_recoleccion/','/reembolso/','/informes/','/notificaciones/','/db-test']:
            with self.subTest(ruta=ruta):self.assertEqual(self.cliente.get(ruta).status_code,404)
        for metodo,ruta in [('PATCH','/pago_virtual/1/sincronizar'),('POST','/evento_pago/'),
                            ('PATCH','/sesiones_usuarios/1/actualizaractividad'),('POST','/usuarios/')]:
            self.assertEqual(self.cliente.request(metodo,ruta,headers={'Origin':self.origen},datos={}).status_code,404)

    def test_operaciones_vigentes_siguen_en_el_esquema(self):
        rutas=self.app.openapi()['paths']
        for ruta,metodo in [('/sesiones_usuarios/iniciar_sesion','post'),('/sesiones_usuarios/mi_sesion','get'),
                            ('/sesiones_usuarios/cerrar_sesion','post'),('/informes/semanal','get'),
                            ('/notificaciones/{id}/reintentar','patch'),('/categorias/','get'),
                            ('/productos/{id}/imagen','post'),('/lecturas/{recurso}','get'),
                            ('/registro/confirmar','post'),('/mi-carrito','get'),('/checkout/webhook','post')]:
            self.assertIn(metodo,rutas[ruta])

    def test_preflight_cors_y_salud_sin_sesion(self):
        r=self.cliente.request('OPTIONS','/mi-carrito/items',headers={
            'Origin':self.origen,'Access-Control-Request-Method':'POST','Access-Control-Request-Headers':'content-type'})
        self.assertEqual(r.status_code,200);self.assertEqual(r.headers['access-control-allow-origin'],self.origen)
        self.assertEqual(self.cliente.get('/health').json(),{'estado':'ok'})

    def test_login_y_webhook_conservan_su_autenticacion(self):
        self.assertEqual(self.cliente.request('POST','/sesiones_usuarios/iniciar_sesion',datos={}).status_code,403)
        self.assertEqual(self.cliente.request('POST','/sesiones_usuarios/iniciar_sesion',headers={'Origin':self.origen},datos={}).status_code,422)
        with patch.dict(os.environ,{'MP_WEBHOOK_SECRET':'secreto-de-prueba'}):
            self.assertEqual(self.cliente.request('POST','/checkout/webhook?data.id=123').status_code,401)

class CookiesYConexionTests(unittest.TestCase):
    def test_login_y_cierre_emiten_secure_httponly_lax(self):
        from app.adapters.inbound.api.routes.usuario import sesiones_usuarios_router as api
        from app.application.dto.schemas.usuario.iniciar_sesion_request import IniciarSesionRequest
        resultado=SimpleNamespace(token='token-de-prueba',expira_en=datetime.now(timezone.utc)+timedelta(hours=8),
            usuario_registro=123,rol='trabajador',tipo_sesion='personal')
        respuesta=Response()
        with patch.object(api,'IniciarSesion') as caso:
            caso.return_value.ejecutar.return_value=resultado
            api.iniciar_sesion(IniciarSesionRequest(usuario_registro=123,password='password-qa'),respuesta,db=Mock())
        for atributo in ['Secure','HttpOnly','SameSite=lax']:self.assertIn(atributo,respuesta.headers['set-cookie'])
        respuesta=Response()
        with patch.object(api,'CerrarMiSesion'):api.cerrar_mi_sesion(respuesta,sesion='token-de-prueba',db=Mock())
        self.assertIn('Secure',respuesta.headers['set-cookie']);self.assertIn('Max-Age=0',respuesta.headers['set-cookie'])

    def test_registro_y_recuperacion_no_permiten_desactivar_secure(self):
        from app.adapters.inbound.api.routes.usuario.registro_router import segura
        from app.adapters.inbound.api.routes.usuario.cuenta_router import cookie
        with patch.dict(os.environ,{'AUTH_COOKIE_SECURE':'false'}):
            self.assertTrue(segura());respuesta=Response();cookie(respuesta,'cuenta_pendiente','token-qa',600)
            for atributo in ['Secure','HttpOnly','SameSite=lax']:self.assertIn(atributo,respuesta.headers['set-cookie'])

    def test_url_railway_usa_psycopg3_y_conserva_parametros(self):
        from sqlalchemy.engine import make_url
        for protocolo in ['postgres','postgresql','postgresql+psycopg']:
            url=make_url(normalizar_url_conexion(protocolo+'://qa:p%40ss@host:5432/qa?sslmode=require'))
            self.assertEqual(url.drivername,'postgresql+psycopg')
            self.assertEqual(url.password,'p@ss');self.assertEqual(url.query['sslmode'],'require')
        self.assertEqual(normalizar_url_conexion('sqlite:///:memory:'),'sqlite:///:memory:')

class RailwayTests(unittest.TestCase):
    def test_spa_api_assets_y_origen_bajo_prefijo(self):
        from app.railway import crear_app
        with tempfile.TemporaryDirectory() as carpeta:
            Path(carpeta,'index.html').write_text('<html>ElectroFacil QA</html>')
            cliente=ClienteASGI(crear_app(carpeta))
            self.assertIn('ElectroFacil QA',cliente.get('/detallePedido').text)
            self.assertEqual(cliente.get('/assets/faltante.js').status_code,404)
            self.assertEqual(cliente.get('/health').status_code,200)
            self.assertEqual(cliente.get('/api/health').status_code,200)
            self.assertEqual(cliente.get('/api/usuarios/').status_code,404)
            self.assertEqual(cliente.request('POST','/api/mi-carrito/items').status_code,403)
            with patch.dict(os.environ,{'MP_WEBHOOK_SECRET':'secreto-de-prueba'}):
                self.assertEqual(cliente.request('POST','/api/checkout/webhook?data.id=123').status_code,401)

@unittest.skipUnless(os.getenv('ELECTROFACIL_TEST_POSTGRES'),'Requiere PostgreSQL temporal.')
class InstalacionPostgresTests(unittest.TestCase):
    def test_instalacion_y_reinicio_conservan_usuarios_y_estado(self):
        import subprocess
        import sys
        from uuid import uuid4
        from alembic.config import Config
        from alembic.script import ScriptDirectory
        from sqlalchemy import create_engine, text
        from sqlalchemy.engine import make_url
        schema='despliegue_'+uuid4().hex
        base=os.environ['ELECTROFACIL_TEST_POSTGRES']
        admin=create_engine(normalizar_url_conexion(base))
        with admin.begin() as db:db.execute(text(f'CREATE SCHEMA {schema}'))
        try:
            url=make_url(normalizar_url_conexion(base)).update_query_dict({'options':f'-csearch_path={schema}'})
            entorno={**os.environ,'DATABASE_URL':url.render_as_string(hide_password=False)}
            backend=Path(__file__).resolve().parents[1]
            config=Config(str(backend/'alembic.ini'))
            config.set_main_option('script_location',str(backend/'alembic'))
            revision_actual=ScriptDirectory.from_config(config).get_current_head()
            def migrar(revision):
                resultado=subprocess.run([sys.executable,'-m','alembic','upgrade',revision],cwd=backend,env=entorno,capture_output=True,text=True)
                self.assertEqual(resultado.returncode,0,resultado.stderr[-2000:])
            migrar('30a628d14021')
            engine=create_engine(url)
            try:
                with engine.begin() as db:
                    db.execute(text("INSERT INTO usuarios (registro,nombre,apellidos,password_hash,correo,estado) VALUES (22300925,'QA','Activo','hash-qa','qa@example.test',true),(22300926,'QA','Inactivo','hash-qa','qa2@example.test',false)"))
                migrar('head')
                migrar('head')
                with engine.connect() as db:
                    self.assertEqual(db.execute(text('SELECT registro,estado FROM usuarios ORDER BY registro')).all(),[(22300925,'activo'),(22300926,'baja')])
                    self.assertEqual(db.execute(text('SELECT version_num FROM alembic_version')).scalar(),revision_actual)
            finally:engine.dispose()
        finally:
            with admin.begin() as db:db.execute(text(f'DROP SCHEMA {schema} CASCADE'))
            admin.dispose()
