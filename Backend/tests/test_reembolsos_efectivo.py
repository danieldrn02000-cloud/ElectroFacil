import unittest
import importlib.util
from pathlib import Path
from datetime import datetime,timedelta,timezone
from unittest.mock import patch
from sqlalchemy import text
from sqlalchemy.sql.elements import TextClause
from app.infrastructure.database import models as m
from app.domain.policies.elegibilidad_reembolso import MOTIVO_VENCIMIENTO
import test_reembolsos_personal as soporte


class ReembolsosEfectivoTests(unittest.TestCase):
    setUp=soporte.ReembolsoPersonalTests.setUp
    tearDown=soporte.ReembolsoPersonalTests.tearDown
    aprobar=soporte.ReembolsoPersonalTests.aprobar

    def test_vencido_pagado_puede_aprobarse_y_finalizarse_solo_una_vez(self):
        pedido=self.db.get(m.OrdenPedidoModel,1)
        pedido.estado_pedido='cancelado';pedido.estado_pago='reembolso pendiente';pedido.metodo_pago='virtual'
        pedido.entregado_en=None;pedido.cancelado_en=datetime.now(timezone.utc)
        pedido.limite_prorroga=datetime.now(timezone.utc)-timedelta(hours=1)
        pedido.motivo_cancelacion=MOTIVO_VENCIMIENTO
        self.db.commit()
        self.aprobar()
        r=self.db.get(m.ReembolsoModel,1)
        self.assertEqual(r.metodo_devolucion,'efectivo')
        with self.assertRaises(ValueError):self.uc.finalizar(self.staff,1,'no-valido')
        self.uc.finalizar(self.staff,1,r.codigo)
        fecha=r.reembolsado_en
        self.uc.finalizar(self.staff,1,r.codigo)
        self.assertEqual(r.reembolsado_en,fecha)
        self.assertTrue(r.finalizado)
        self.assertIsNone(r.mercadopago_refund_id)
        self.assertEqual(self.db.get(m.ProductoModel,1).stock_fisico,100)

    def test_migracion_desbloquea_aprobados_en_linea_y_sustituye_correo_pendiente(self):
        r=self.db.get(m.ReembolsoModel,1)
        r.estado_solicitud='aprobado';r.metodo_devolucion='en_linea';r.codigo=None
        self.db.add(m.NotificacionModel(usuario_registro=123,tipo='reembolso_decision',destinatario='123@example.test',
            clave_evento='reembolso-decision:1',estado='pendiente',intentos=0,contexto={'texto':'En línea pendiente'}))
        self.db.commit()
        self.ejecutar_migracion()
        self.db.expire_all();r=self.db.get(m.ReembolsoModel,1)
        self.assertEqual(r.metodo_devolucion,'efectivo')
        self.assertRegex(r.codigo,r'^[0-9]{6}$')
        avisos=self.db.query(m.NotificacionModel).order_by(m.NotificacionModel.id).all()
        self.assertEqual((avisos[0].estado,avisos[0].intentos),('fallido',5))
        self.assertEqual(avisos[1].estado,'pendiente')
        self.assertIn(r.codigo,avisos[1].contexto['texto'])
        self.uc.finalizar(self.staff,1,r.codigo)
        self.assertTrue(self.db.get(m.ReembolsoModel,1).finalizado)

    def test_migracion_conserva_devoluciones_ya_registradas(self):
        r=self.db.get(m.ReembolsoModel,1)
        r.estado_solicitud='aprobado';r.metodo_devolucion='en_linea';r.finalizado=True
        r.reembolsado_en=datetime.now(timezone.utc);r.mercadopago_refund_id='historico'
        self.db.commit()
        self.ejecutar_migracion();self.db.expire_all()
        self.assertEqual(self.db.get(m.ReembolsoModel,1).metodo_devolucion,'en_linea')
        self.assertEqual(self.db.query(m.NotificacionModel).count(),0)

    def ejecutar_migracion(self):
        ruta=Path(__file__).parents[1]/'alembic/versions/f7b329d016ef_reembolsos_solo_efectivo.py'
        spec=importlib.util.spec_from_file_location('migracion_efectivo',ruta)
        migracion=importlib.util.module_from_spec(spec);spec.loader.exec_module(migracion)
        db=self.db
        class Conexion:
            def execute(self,consulta,parametros=None):
                # SQLite solo omite el bloqueo PostgreSQL; ejecuta las mismas lecturas y escrituras.
                if isinstance(consulta,TextClause):consulta=text(str(consulta).replace('FOR UPDATE OF r',''))
                return db.execute(consulta,parametros or {})
        with patch.object(migracion.op,'get_bind',return_value=Conexion()):migracion.upgrade()
        self.db.commit()
