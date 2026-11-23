"""Integración opcional: ELECTROFACIL_TEST_POSTGRES debe señalar una BD de pruebas.
Cada caso crea y elimina exclusivamente su propio esquema temporal.
"""
import importlib.util
import json
import os
from pathlib import Path
import unittest
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

import test_cancelacion_checkout as soporte
from sqlalchemy import create_engine, MetaData, CheckConstraint, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session
from alembic.migration import MigrationContext
from alembic.operations import Operations
from app.infrastructure.database.database import Base
from app.infrastructure.database import models as m
from app.adapters.outbound.eventos.correos_pedidos import encolar_correo, procesar_correos
from app.domain.policies.vencimiento_pedido import siguiente_vencimiento
from app.adapters.outbound.repositories.pedido.postgres_vencimiento_pedido_repository import PostgresVencimientoPedidoRepository

URL=os.getenv('ELECTROFACIL_TEST_POSTGRES')


@unittest.skipUnless(URL, 'Requiere PostgreSQL temporal: ELECTROFACIL_TEST_POSTGRES.')
class AgendaPostgresTests(unittest.TestCase):
    def setUp(self):
        self.schema='agenda_qa_'+uuid4().hex
        url=make_url(URL).set(drivername='postgresql+psycopg')
        self.admin=create_engine(url)
        with self.admin.begin() as db:db.execute(text(f'CREATE SCHEMA {self.schema}'))
        self.addCleanup(self.eliminar)
        self.engine=create_engine(url,connect_args={'options':f'-csearch_path={self.schema}'})
        metadata=MetaData()
        for tabla in Base.metadata.tables.values():tabla.to_metadata(metadata)
        nuevos={'proximo_recordatorio_en','proximo_vencimiento_en','proximo_intento_en'}
        for tabla in metadata.tables.values():
            for indice in list(tabla.indexes):
                if any(c.name in nuevos for c in indice.columns):tabla.indexes.remove(indice)
            for constraint in list(tabla.constraints):
                if isinstance(constraint,CheckConstraint):tabla.constraints.remove(constraint)
            for columna in list(tabla.c):
                if columna.name in nuevos:tabla._columns.remove(columna)
        self.inicio=datetime.now(timezone.utc)-timedelta(hours=2)
        with self.engine.begin() as db:
            metadata.create_all(db)
            db.execute(text("""INSERT INTO usuarios(registro,nombre,apellidos,correo,password_hash,rol,estado)
                VALUES(123,'Cliente','QA','qa@example.test','hash-prueba','cliente','activo')"""))
            db.execute(text("""INSERT INTO ordenes_pedido(id,registro_usuario,metodo_pago,total,estado_pedido,estado_pago,
                clave_idempotencia,fecha_programada,listo_en,limite_retiro,limite_prorroga)
                VALUES(1,123,'fisico',24,'listo','pendiente','qa-agenda',:inicio,:inicio,:retiro,:prorroga)"""),
                {'inicio':self.inicio,'retiro':self.inicio+timedelta(days=1),'prorroga':self.inicio+timedelta(days=2)})
            ruta=Path(__file__).parents[1]/'alembic/versions/f92b14c607de_agenda_correos_y_vencimientos.py'
            spec=importlib.util.spec_from_file_location('migracion_agenda_qa',ruta)
            self.migracion=importlib.util.module_from_spec(spec);spec.loader.exec_module(self.migracion)
            with patch.object(self.migracion,'op',Operations(MigrationContext.configure(db))):self.migracion.upgrade()
        self.db=Session(self.engine)
        self.addCleanup(self.db.close)

    def eliminar(self):
        if hasattr(self,'engine'):self.engine.dispose()
        with self.admin.begin() as db:db.execute(text(f'DROP SCHEMA {self.schema} CASCADE'))
        self.admin.dispose()

    def test_migracion_recupera_pedido_existente_y_redondea_franja(self):
        p=self.db.get(m.OrdenPedidoModel,1)
        self.assertIsNotNone(p.proximo_recordatorio_en)
        self.assertEqual(p.proximo_vencimiento_en,siguiente_vencimiento(p))
        self.assertEqual((p.proximo_vencimiento_en.minute%10,p.proximo_vencimiento_en.second),(0,0))
        enviados=[]
        correo=SimpleNamespace(enviar_pedido=lambda *datos:enviados.append(datos))
        procesar_correos(lambda:Session(self.engine),correo)
        self.assertEqual(len(enviados),1)
        self.assertIn('esperando',enviados[0][1])
        self.db.expire_all()
        self.assertEqual(p.proximo_recordatorio_en,self.inicio+timedelta(hours=24))
        procesar_correos(lambda:Session(self.engine),correo)
        self.assertEqual(len(enviados),1)

    def test_preparar_conserva_siguiente_hora_y_aviso_inicial(self):
        p=self.db.get(m.OrdenPedidoModel,1)
        p.estado_pedido='pendiente';p.listo_en=p.limite_retiro=p.limite_prorroga=None
        self.db.commit();self.db.refresh(p)
        self.assertIsNone(p.proximo_recordatorio_en);self.assertIsNone(p.proximo_vencimiento_en)
        ahora=datetime.now(timezone.utc)
        p.estado_pedido='listo';p.listo_en=ahora;p.limite_retiro=ahora+timedelta(days=1);p.limite_prorroga=ahora+timedelta(days=2)
        encolar_correo(self.db,p,ahora);self.db.commit();self.db.refresh(p)
        self.assertEqual(p.proximo_recordatorio_en,ahora+timedelta(hours=1))
        self.assertEqual(self.db.query(m.NotificacionModel).count(),1)
        self.assertEqual(p.proximo_vencimiento_en,siguiente_vencimiento(p))

    def test_cancelar_invalida_outbox_y_elimina_las_dos_fechas(self):
        p=self.db.get(m.OrdenPedidoModel,1)
        encolar_correo(self.db,p,datetime.now(timezone.utc));self.db.commit()
        p.estado_pedido='cancelado';p.cancelado_en=datetime.now(timezone.utc);self.db.commit();self.db.refresh(p)
        n=self.db.query(m.NotificacionModel).one()
        self.assertEqual((n.estado,n.intentos),('fallido',5))
        self.assertIsNone(n.proximo_intento_en)
        self.assertIsNone(p.proximo_recordatorio_en);self.assertIsNone(p.proximo_vencimiento_en)

    def test_reprogramar_invalida_ciclo_y_preparar_crea_una_secuencia_nueva(self):
        p=self.db.get(m.OrdenPedidoModel,1)
        encolar_correo(self.db,p,datetime.now(timezone.utc));self.db.commit()
        p.estado_pedido='pendiente';p.fecha_programada+=timedelta(days=1)
        p.listo_en=p.limite_retiro=p.limite_prorroga=None
        self.db.commit();self.db.refresh(p)
        self.assertIsNone(p.proximo_recordatorio_en)
        self.assertEqual(self.db.query(m.NotificacionModel).one().intentos,5)
        ahora=datetime.now(timezone.utc)
        p.estado_pedido='listo';p.listo_en=ahora
        p.limite_retiro=ahora+timedelta(days=2);p.limite_prorroga=ahora+timedelta(days=3)
        encolar_correo(self.db,p,ahora);self.db.commit();self.db.refresh(p)
        self.assertEqual(p.proximo_recordatorio_en,ahora+timedelta(hours=1))
        self.assertEqual(self.db.query(m.NotificacionModel).filter_by(estado='pendiente').count(),1)

    def test_notifica_solo_despues_de_commit_y_rollback_conserva_tareas(self):
        import psycopg
        with psycopg.connect(URL,autocommit=True) as escucha:
            escucha.execute('LISTEN electrofacil_pedidos')
            p=self.db.get(m.OrdenPedidoModel,1)
            p.estado_pedido='cancelado';p.cancelado_en=datetime.now(timezone.utc)
            self.db.flush()
            self.assertEqual(list(escucha.notifies(timeout=0.05)),[])
            self.db.rollback()
            self.assertEqual(list(escucha.notifies(timeout=0.05)),[])
            self.db.refresh(p);self.assertIsNotNone(p.proximo_vencimiento_en)
            p.estado_pedido='cancelado';p.cancelado_en=datetime.now(timezone.utc);self.db.commit()
            recursos={json.loads(n.payload)['recurso'] for n in escucha.notifies(timeout=0.1)}
            self.assertEqual(recursos,{'agenda_correos','agenda_vencimientos'})

    def test_prorroga_recalcula_y_finalizar_anula_planificacion(self):
        p=self.db.get(m.OrdenPedidoModel,1)
        p.estado_pedido='prorroga';self.db.commit();self.db.refresh(p)
        self.assertEqual(p.proximo_vencimiento_en,siguiente_vencimiento(p))
        self.assertGreaterEqual(p.proximo_vencimiento_en,p.limite_prorroga)
        p.estado_pedido='finalizado';p.entregado_en=datetime.now(timezone.utc)
        self.db.commit();self.db.refresh(p)
        self.assertIsNone(p.proximo_vencimiento_en);self.assertIsNone(p.proximo_recordatorio_en)
        # Una actualización tardía no puede reactivar la agenda de un pedido finalizado.
        p.proximo_vencimiento_en=datetime.now(timezone.utc)+timedelta(minutes=10)
        self.db.commit();self.db.refresh(p)
        self.assertIsNone(p.proximo_vencimiento_en)

    def test_downgrade_y_upgrade_sin_perder_pedidos(self):
        self.db.close()
        with self.engine.begin() as db:
            with patch.object(self.migracion,'op',Operations(MigrationContext.configure(db))):
                self.migracion.downgrade();self.migracion.upgrade()
        self.assertIsNotNone(self.db.get(m.OrdenPedidoModel,1).proximo_recordatorio_en)

    def preparar_reserva(self, cupo=1):
        base=datetime(2026,11,24,17,tzinfo=timezone.utc)
        self.db.add(m.CategoriaModel(id=1,nombre='QA',activa=True));self.db.flush()
        self.db.add(m.ProductoModel(id=1,categoria_id=1,nombre='QA',precio=12,stock_fisico=100,
            stock_reservado=2,stock_disponible=98,stock_referencia=5,porcentaje_escasez=0,activo=True))
        self.db.add(m.FranjaRecoleccionModel(id=1,inicio=base,cupo=cupo,activo=True));self.db.flush()
        p=self.db.get(m.OrdenPedidoModel,1)
        p.franja_id=1;p.fecha_programada=base;p.listo_en=base
        p.limite_retiro=base+timedelta(minutes=3);p.limite_prorroga=base+timedelta(days=1,minutes=3)
        self.db.add(m.DetallePedidoModel(orden_pedido_id=1,producto_id=1,cantidad=2,precio_unitario=12,
            nombre_producto='QA',activo=True,listo=True))
        self.db.commit()
        return p,base

    def test_revisa_solo_en_su_franja_y_cancela_liberando_una_vez(self):
        p,base=self.preparar_reserva()
        repo=PostgresVencimientoPedidoRepository(self.db)
        self.assertEqual(repo.procesar(base)['actualizados'],0)
        self.assertEqual(repo.procesar(base+timedelta(minutes=10))['actualizados'],1)
        self.db.refresh(p);self.assertEqual(p.estado_pedido,'prorroga')
        self.assertEqual(p.proximo_vencimiento_en,base+timedelta(days=1,minutes=10))
        fin=base+timedelta(days=1,minutes=10)
        self.assertEqual(repo.procesar(fin)['actualizados'],1)
        self.assertEqual(repo.procesar(fin)['actualizados'],0)
        self.db.refresh(p);self.assertEqual(p.estado_pedido,'cancelado')
        self.assertIsNone(p.proximo_vencimiento_en)
        producto=self.db.get(m.ProductoModel,1)
        self.assertEqual((producto.stock_fisico,producto.stock_reservado,producto.stock_disponible),(100,0,100))
        self.assertEqual(self.db.get(m.FranjaRecoleccionModel,1).cupo,0)
        self.assertEqual(self.db.query(m.MovimientoInventarioModel).count(),1)

    def test_inconsistencia_se_reprograma_sin_bucle_ni_liberacion_parcial(self):
        p,base=self.preparar_reserva(cupo=0)
        repo=PostgresVencimientoPedidoRepository(self.db)
        fin=base+timedelta(days=1,minutes=10)
        self.assertEqual(repo.procesar(fin)['errores'],[1])
        self.db.refresh(p)
        self.assertEqual(p.proximo_vencimiento_en,fin+timedelta(minutes=10))
        self.assertEqual(repo.procesar(fin)['consultados'],0)
        self.assertEqual(self.db.get(m.ProductoModel,1).stock_reservado,2)
        self.assertEqual(self.db.query(m.MovimientoInventarioModel).count(),0)
