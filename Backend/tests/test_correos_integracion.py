import asyncio
import importlib.util
import os
from pathlib import Path
import unittest
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import patch
from contextlib import ExitStack
from sqlalchemy import text, event
from sqlalchemy.orm import Session, sessionmaker
from alembic.migration import MigrationContext
from alembic.operations import Operations
import test_agenda_postgres as soporte
from app.infrastructure.database import models as m
from app.adapters.outbound.eventos import correos_pedidos as pedidos
from app.adapters.outbound.eventos import correos_pagos as pagos
from app.adapters.outbound.eventos import correos_reembolsos as reembolsos
from app.adapters.outbound.eventos import postgres_pedidos as eventos


@unittest.skipUnless(os.getenv('ELECTROFACIL_TEST_POSTGRES'),'Requiere PostgreSQL temporal.')
class CorreosIntegracionTests(unittest.IsolatedAsyncioTestCase):
    setUp=soporte.AgendaPostgresTests.setUp
    eliminar=soporte.AgendaPostgresTests.eliminar

    def migrar(self):
        ruta=Path(__file__).parents[1]/'alembic/versions/fb410d6e9a72_recuperar_correos_pedidos.py'
        spec=importlib.util.spec_from_file_location('migracion_recuperar_correos_qa',ruta)
        modulo=importlib.util.module_from_spec(spec);spec.loader.exec_module(modulo)
        with self.engine.begin() as db:
            with patch.object(modulo,'op',Operations(MigrationContext.configure(db))):modulo.upgrade()
        return modulo

    async def test_zona_horaria_distinta_no_invalida_el_mismo_ciclo(self):
        p=self.db.get(m.OrdenPedidoModel,1)
        ahora=datetime.now(timezone.utc)
        pedidos.encolar_correo(self.db,p,ahora);self.db.commit()
        aviso=self.db.query(m.NotificacionModel).one();clave=aviso.clave_evento
        enviados=[]
        def sesion_mexico():
            db=Session(self.engine)
            db.execute(text("SET TIME ZONE 'America/Mexico_City'"))
            return db
        with sesion_mexico() as db:
            leido=db.get(m.OrdenPedidoModel,1)
            # La comparación anterior de isoformat fallaba para estos dos instantes iguales.
            self.assertNotIn(leido.listo_en.isoformat(),clave)
        pedidos.procesar_correos(sesion_mexico,SimpleNamespace(enviar_pedido=lambda *args:enviados.append(args)),ahora=ahora)
        self.assertEqual(len(enviados),1)
        self.db.expire_all();self.assertEqual(aviso.estado,'enviado')
        # Otro encolado de esa fase, con otro offset, no crea una segunda notificación.
        with sesion_mexico() as db:
            pedidos.encolar_correo(db,db.get(m.OrdenPedidoModel,1),ahora);db.commit()
        self.db.expire_all();self.assertEqual(self.db.query(m.NotificacionModel).count(),1)

    async def test_migracion_recupera_solo_correos_vigentes_nunca_enviados(self):
        p=self.db.get(m.OrdenPedidoModel,1)
        for tipo in ['hora','listo']:
            self.db.add(m.NotificacionModel(usuario_registro=123,tipo='pedido_recordatorio',destinatario='qa@example.test',
                clave_evento=f'correo-pedido:1:{p.listo_en.isoformat()}:{tipo}',estado='fallido',intentos=5,
                error='Aviso fuera de vigencia.',contexto={'pedido':1,'ciclo':p.listo_en.isoformat(),'asunto':'QA','texto':'QA'}))
        self.db.commit();self.migrar();self.db.expire_all()
        actuales=self.db.query(m.NotificacionModel).all()
        self.assertEqual([(n.estado,n.intentos) for n in actuales if n.clave_evento.endswith(':hora')],[('pendiente',0)])
        self.assertEqual([(n.estado,n.intentos) for n in actuales if n.clave_evento.endswith(':listo')],[('fallido',5)])

    async def test_confirmacion_de_creacion_es_idempotente_y_se_envia_en_pendiente(self):
        p=self.db.get(m.OrdenPedidoModel,1)
        p.estado_pedido='pendiente';p.listo_en=p.limite_retiro=p.limite_prorroga=None
        self.db.commit();self.migrar()
        pedidos.encolar_pedido_creado(self.db,p);self.db.commit()
        pedidos.encolar_pedido_creado(self.db,p);self.db.commit()
        self.assertEqual(self.db.query(m.NotificacionModel).count(),1)
        enviados=[]
        pedidos.procesar_correos(lambda:Session(self.engine),SimpleNamespace(enviar_pedido=lambda *args:enviados.append(args)))
        self.assertEqual(len(enviados),1)
        self.assertIn('pedido #1',enviados[0][1])
        self.assertIn('pago en mostrador',enviados[0][2])

    async def test_lifespan_recupera_y_envia_sin_listen_sin_sondeo_ni_envios_tras_rollback(self):
        p=self.db.get(m.OrdenPedidoModel,1)
        p.estado_pedido='pendiente';p.listo_en=p.limite_retiro=p.limite_prorroga=None
        self.db.commit();self.migrar()
        fabrica=sessionmaker(bind=self.engine,autoflush=False)
        def agregar(tipo,clave):
            with fabrica() as db:
                db.add(m.NotificacionModel(usuario_registro=123,tipo=tipo,destinatario='qa@example.test',
                    clave_evento=clave,estado='pendiente',intentos=0,contexto={'asunto':'QA','texto':'QA'}));db.commit()
        agregar('pago_aprobado','pago-pendiente-al-arrancar')
        enviados=[];consultas=[]
        correo=SimpleNamespace(enviar_pedido=lambda *args:enviados.append(args),enviar_reembolso=lambda *args:enviados.append(args))
        async def listen_no_disponible(self):await asyncio.Event().wait()
        def sql(*args):consultas.append(1)
        event.listen(self.engine,'before_cursor_execute',sql)
        self.addCleanup(lambda:event.remove(self.engine,'before_cursor_execute',sql))
        async def esperar(cantidad):
            for _ in range(100):
                if len(enviados)>=cantidad:return
                await asyncio.sleep(.01)
            self.fail(f'Se esperaban {cantidad} envíos; hubo {len(enviados)}.')
        with ExitStack() as parches:
            for modulo in (pedidos,pagos,reembolsos):
                parches.enter_context(patch.object(modulo,'SessionLocal',fabrica))
                parches.enter_context(patch.object(modulo,'CorreoResend',return_value=correo))
            parches.enter_context(patch.object(eventos.EscuchaPedidos,'ejecutar',listen_no_disponible))
            async with eventos.ciclo_avisos(SimpleNamespace(state=SimpleNamespace())):
                await esperar(1)
                await asyncio.to_thread(agregar,'reembolso_decision','correo-tras-commit-local')
                await esperar(2)
                def preparar():
                    with fabrica() as db:
                        pedido=db.get(m.OrdenPedidoModel,1)
                        ahora=datetime.now(timezone.utc)
                        pedido.estado_pedido='listo';pedido.listo_en=ahora
                        pedido.limite_retiro=ahora+timedelta(days=1);pedido.limite_prorroga=ahora+timedelta(days=2)
                        pedidos.encolar_correo(db,pedido,ahora);db.commit()
                await asyncio.to_thread(preparar)
                await esperar(3) # INSERT SQL del recordatorio también despierta el emisor.
                await asyncio.sleep(.05)
                def rollback():
                    with fabrica() as db:
                        db.add(m.NotificacionModel(usuario_registro=123,tipo='pago_aprobado',destinatario='qa@example.test',
                            clave_evento='no-enviar-rollback',estado='pendiente',intentos=0,contexto={'asunto':'QA','texto':'QA'}))
                        db.flush();db.rollback()
                await asyncio.to_thread(rollback)
                await asyncio.sleep(.05)
                cantidad=len(consultas)
                await asyncio.sleep(.1)
                self.assertEqual(len(consultas),cantidad)
                self.assertEqual(len(enviados),3)

    async def test_aliases_de_zona_horaria_no_envian_dos_veces_la_misma_fase(self):
        p=self.db.get(m.OrdenPedidoModel,1)
        ahora=datetime.now(timezone.utc)
        for desplazamiento in [timezone.utc,timezone(timedelta(hours=-6))]:
            ciclo=p.listo_en.astimezone(desplazamiento).isoformat()
            self.db.add(m.NotificacionModel(usuario_registro=123,tipo='pedido_recordatorio',destinatario='qa@example.test',
                clave_evento=f'correo-pedido:1:{ciclo}:hora',estado='pendiente',intentos=0,
                contexto={'pedido':1,'ciclo':ciclo,'asunto':'QA','texto':'QA'}))
        self.db.commit();enviados=[]
        pedidos.procesar_correos(lambda:Session(self.engine),SimpleNamespace(enviar_pedido=lambda *args:enviados.append(args)),ahora=ahora)
        self.assertEqual(len(enviados),1)
        self.db.expire_all()
        self.assertEqual(self.db.query(m.NotificacionModel).filter_by(estado='enviado').count(),1)
