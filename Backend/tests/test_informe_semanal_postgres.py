import os
import unittest
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import patch, Mock
from sqlalchemy.orm import Session
from sqlalchemy import text
from fastapi import FastAPI
from cliente_asgi import ClienteASGI
import test_agenda_postgres as soporte
from app.infrastructure.database import models as m
from app.domain.policies.informe_semanal import periodo_semanal
from app.application.use_cases.miscelaneos.informes_UC.ConsultarSemanal import ConsultarSemanal
from app.adapters.outbound.repositories.miscelaneos.postgres_informe_semanal_repository import PostgresInformeSemanalRepository
from app.adapters.inbound.api.routes.miscelaneos import informes_router as api


@unittest.skipUnless(os.getenv('ELECTROFACIL_TEST_POSTGRES'),'Requiere PostgreSQL temporal.')
class InformePostgresTests(unittest.TestCase):
    setUp=soporte.AgendaPostgresTests.setUp
    eliminar=soporte.AgendaPostgresTests.eliminar

    def preparar(self):
        self.db.query(m.OrdenPedidoModel).delete();self.db.commit()
        self.db.add_all([m.CategoriaModel(id=1,nombre='Resistencias',activa=True),
                         m.CategoriaModel(id=2,nombre='Capacitores',activa=True),
                         m.CategoriaModel(id=3,nombre='Categoría nueva',activa=True),
                         m.CategoriaModel(id=4,nombre='Retirada',activa=False)])
        self.db.flush()
        for id,cat,stock in [(1,1,0),(2,1,4),(3,2,30),(4,4,30)]:
            self.db.add(m.ProductoModel(id=id,categoria_id=cat,nombre=f'QA {id}',precio=10,
                stock_fisico=stock,stock_reservado=0,stock_disponible=stock,stock_referencia=5,porcentaje_escasez=0,activo=True))
        self.db.commit()
        self.ahora=datetime(2026,11,24,18,tzinfo=timezone.utc)
        self.p=periodo_semanal(date(2026,11,18),self.ahora)

    def pedido(self,id,creado,entregado=None,cancelado=None,total='10',productos=((1,1),),mostrador=False):
        estado='cancelado' if cancelado else ('mostrador' if mostrador else 'finalizado') if entregado else 'pendiente'
        self.db.add(m.OrdenPedidoModel(id=id,registro_usuario=123,creado_en=creado,entregado_en=entregado,
            cancelado_en=cancelado,metodo_pago='fisico',total=Decimal(total),estado_pedido=estado,
            estado_pago='finalizado' if entregado else 'pendiente',clave_idempotencia=f'qa-semanal-{id}'))
        self.db.flush()
        for producto,cantidad in productos:
            self.db.add(m.DetallePedidoModel(orden_pedido_id=id,producto_id=producto,cantidad=cantidad,precio_unitario=10,nombre_producto='QA',activo=True,listo=True))
        self.db.commit()

    def informe(self):
        return ConsultarSemanal(PostgresInformeSemanalRepository(self.db)).ejecutar(SimpleNamespace(rol='trabajador'),date(2026,11,18),self.ahora)

    def test_fechas_independientes_y_uniones_no_duplican_pedidos(self):
        self.preparar()
        lunes=self.p.desde
        self.pedido(1,lunes-timedelta(days=2),entregado=lunes+timedelta(hours=3),total='60',productos=((1,2),(2,1),(3,3)))
        self.pedido(2,lunes+timedelta(days=1),cancelado=lunes+timedelta(days=3),productos=((3,1),))
        self.pedido(3,lunes+timedelta(days=2),entregado=lunes+timedelta(days=2),total='20',productos=((3,2),),mostrador=True)
        informe=self.informe()
        self.assertEqual(informe['resumen']['entregados'],2)
        self.assertEqual(informe['resumen']['realizados'],2)
        self.assertEqual(informe['resumen']['cancelados'],1)
        self.assertEqual(informe['resumen']['ingresos'],'80.00')
        self.assertEqual(informe['resumen']['componentes'],8)
        categorias={c['id']:c for c in informe['categorias']}
        self.assertEqual(categorias[1]['entregados'],1) # Dos productos, un solo pedido.
        self.assertEqual(categorias[2]['entregados'],2)
        self.assertEqual(categorias[1]['agotados'],1)
        self.assertEqual(categorias[1]['escasos'],1)
        self.assertEqual(categorias[2]['realizados'],2)
        self.assertEqual(categorias[3]['entregados'],0)
        self.assertEqual([c['id'] for c in informe['categorias']],[2,1,3,4])
        self.assertEqual(informe['hallazgos']['prioridades'][0],1)
        self.assertEqual(sum(Decimal(c['ingresos']) for c in informe['categorias']),Decimal('80'))

    def test_limites_mexico_no_incluyen_siguiente_lunes(self):
        self.preparar()
        lunes=self.p.desde
        self.pedido(1,lunes-timedelta(microseconds=1),entregado=lunes-timedelta(microseconds=1))
        self.pedido(2,lunes,entregado=lunes)
        siguiente=lunes+timedelta(days=7)
        self.pedido(3,siguiente-timedelta(microseconds=1),entregado=siguiente-timedelta(microseconds=1))
        self.pedido(4,siguiente,entregado=siguiente)
        informe=self.informe()
        self.assertEqual((informe['resumen']['entregados'],informe['resumen']['realizados']),(2,2))
        self.assertEqual(informe['anterior']['entregados'],1)
        self.assertEqual(informe['dias'][0]['entregados'],1)
        self.assertEqual(informe['dias'][-1]['entregados'],1)
        self.assertEqual(informe['hallazgos']['entregas_fin_semana'],1)

    def test_nueva_categoria_se_incluye_sin_ventas_y_sin_limite_de_cien_pedidos(self):
        self.preparar()
        self.db.add(m.CategoriaModel(id=5,nombre='Nueva después del primer informe',activa=True));self.db.commit()
        for id in range(1,106):self.pedido(id,self.p.desde+timedelta(hours=1),entregado=self.p.desde+timedelta(hours=2))
        informe=self.informe()
        self.assertEqual(informe['resumen']['entregados'],105)
        self.assertEqual(informe['categorias'][0]['entregados'],105)
        self.assertEqual(len(informe['categorias']),5)

    def test_semana_en_curso_no_cuenta_eventos_futuros(self):
        self.preparar()
        self.pedido(1,self.ahora-timedelta(hours=1),entregado=self.ahora-timedelta(minutes=1))
        self.pedido(2,self.ahora+timedelta(hours=1),entregado=self.ahora+timedelta(hours=2))
        informe=ConsultarSemanal(PostgresInformeSemanalRepository(self.db)).ejecutar(SimpleNamespace(rol='administrador'),ahora=self.ahora)
        self.assertTrue(informe['periodo']['en_curso'])
        self.assertEqual(informe['resumen']['entregados'],1)

    def test_endpoint_personal_y_no_confunde_semanal_con_id(self):
        self.preparar()
        app=FastAPI();app.include_router(api.router)
        actor=SimpleNamespace(rol='trabajador')
        app.dependency_overrides[api.requerir_personal]=lambda:actor
        def sesion():
            with Session(self.engine) as db:yield db
        app.dependency_overrides[api.get_db]=sesion
        with ClienteASGI(app) as cliente:
            r=cliente.get('/informes/semanal?semana=2026-11-18')
            self.assertEqual(r.status_code,200,r.text)
            self.assertEqual(r.headers['cache-control'],'no-store')
            self.assertEqual(r.json()['periodo']['inicio'],'2026-11-16')
            self.assertEqual(cliente.get('/informes/semanal?semana=no-fecha').status_code,422)
            self.assertEqual(cliente.get('/informes/semanal?semana=9999-01-01').status_code,400)

    def test_migracion_indices_se_aplica_y_revierte(self):
        import importlib.util
        from pathlib import Path
        from alembic.operations import Operations
        from alembic.migration import MigrationContext
        self.db.close()
        ruta=Path(__file__).parents[1]/'alembic/versions/fa30d61529e4_indices_informe_semanal.py'
        spec=importlib.util.spec_from_file_location('indices_informe_qa',ruta)
        migracion=importlib.util.module_from_spec(spec);spec.loader.exec_module(migracion)
        with self.engine.begin() as db:
            # La metadata actual incluye los índices; simular la versión anterior.
            for nombre in ['creacion','entrega','cancelacion']:
                db.execute(text(f'DROP INDEX ix_pedidos_informe_{nombre}'))
            with patch.object(migracion,'op',Operations(MigrationContext.configure(db))):
                migracion.upgrade();migracion.downgrade();migracion.upgrade()
            cantidad=db.execute(text("SELECT count(*) FROM pg_indexes WHERE schemaname=:esquema AND indexname LIKE 'ix_pedidos_informe_%'"),{'esquema':self.schema}).scalar_one()
            self.assertEqual(cantidad,3)
