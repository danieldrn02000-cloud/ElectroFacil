import os
import unittest
from unittest.mock import patch
from datetime import datetime,timezone,timedelta
from decimal import Decimal
from types import SimpleNamespace
from sqlalchemy import create_engine, MetaData, CheckConstraint
from sqlalchemy.orm import Session

# Base local sin conexiones externas. SQLite verifica transacciones; no simula bloqueos de PostgreSQL.
os.environ.setdefault('DATABASE_URL','sqlite://')
from app.infrastructure.database.database import Base
from app.infrastructure.database import models as m
from app.adapters.outbound.pagos.postgres_checkout import PostgresCheckout
from app.domain.policies.error_checkout import ErrorCheckout

class Proveedor:
    def __init__(self): self.pagos=[];self.expiraciones=0;self.falla=False
    def pagos_cancelacion(self,id): return list(self.pagos)
    def expirar_preferencia(self,id,referencia):
        self.expiraciones+=1
        if self.falla: raise RuntimeError('Conexión no disponible')
    def pago(self,id): return next(p for p in self.pagos if str(p['id'])==str(id))
    def cancelar_pago(self,id,clave):
        pago=self.pago(id);pago['status']='cancelled';return pago

class CancelacionTests(unittest.TestCase):
    def setUp(self):
        self.entorno=patch.dict(os.environ,{'MP_COLLECTOR_ID':'123','MP_TEST_MODE':'true','REGISTRATION_CODE_SECRET':'secreto-de-prueba-con-mas-de-32-caracteres'})
        self.entorno.start()
        self.engine=create_engine('sqlite://')
        metadata=MetaData()
        for tabla in Base.metadata.tables.values(): tabla.to_metadata(metadata)
        for tabla in metadata.tables.values():
            for c in list(tabla.constraints):
                if isinstance(c,CheckConstraint):tabla.constraints.remove(c)
        metadata.create_all(self.engine)
        self.db=Session(self.engine,autoflush=False)
        for reg in [123,124]:self.db.add(m.UsuarioModel(registro=reg,nombre='QA',apellidos='QA',correo=f'{reg}@example.test',password_hash='qa',rol='cliente',estado='activo'))
        self.db.add(m.CategoriaModel(nombre='QA',activa=True));self.db.flush()
        self.db.add(m.ProductoModel(categoria_id=1,nombre='QA',precio=12,stock_fisico=100,stock_reservado=2,stock_disponible=98,stock_referencia=5,porcentaje_escasez=0,activo=True))
        self.db.add(m.CarritoModel(registro_usuario=123,estado=True));self.db.add(m.FranjaRecoleccionModel(inicio=datetime.now(timezone.utc)+timedelta(days=1),cupo=1,activo=True));self.db.flush()
        self.db.add(m.ItemCarritoModel(carrito_id=1,producto_id=1,cantidad=2,activo=True))
        self.i=m.IntentoCheckoutModel(id='qa',registro=123,carrito_id=1,franja_id=1,fecha_programada=datetime.now(timezone.utc)+timedelta(days=1),total=Decimal('24'),items=[{'producto_id':1,'precio':'12','nombre':'QA','cantidad':2}],estado='pendiente',preference_id='pref',checkout_url='https://www.mercadopago.com.mx/qa')
        self.db.add(self.i);self.db.commit()
        self.mp=Proveedor();self.repo=PostgresCheckout(self.db,self.mp);self.actor=SimpleNamespace(registro=123,rol='cliente')
    def tearDown(self):self.db.close();self.engine.dispose();self.entorno.stop()
    def pago(self,estado):return {'id':777,'external_reference':'qa','status':estado,'collector_id':123,'currency_id':'MXN','transaction_amount':24,'live_mode':False}
    def avanzar(self):
        self.i.cancelacion_solicitada_en=datetime.now(timezone.utc)-timedelta(seconds=61);self.db.commit()
    def test_libera_una_vez_y_conserva_stock_fisico(self):
        self.assertEqual(self.repo.cancelar(self.actor,'qa')['estado'],'cancelando')
        self.assertEqual(self.db.get(m.ProductoModel,1).stock_reservado,2)
        self.avanzar();self.assertEqual(self.repo.reconciliar_cancelacion('qa')['estado'],'cancelado')
        self.repo.cancelar(self.actor,'qa')
        p=self.db.get(m.ProductoModel,1)
        self.assertEqual((p.stock_fisico,p.stock_reservado,p.stock_disponible),(100,0,100))
        self.assertEqual(self.db.get(m.FranjaRecoleccionModel,1).cupo,0)
        self.assertEqual(self.db.query(m.MovimientoInventarioModel).count(),1)
    def test_fallo_remoto_conserva_reserva(self):
        self.mp.falla=True
        with self.assertRaises(RuntimeError):self.repo.cancelar(self.actor,'qa')
        self.db.rollback()
        self.assertEqual(self.db.get(m.ProductoModel,1).stock_reservado,2)
        self.assertEqual(self.db.get(m.FranjaRecoleccionModel,1).cupo,1)
    def test_propiedad(self):
        with self.assertRaises(LookupError):self.repo.cancelar(SimpleNamespace(registro=124,rol='cliente'),'qa')
    @patch('app.adapters.outbound.pagos.postgres_checkout.registrar_aviso_pedido')
    def test_aprobado_crea_pedido_y_no_libera_reserva(self,aviso):
        self.mp.pagos=[self.pago('approved')]
        r=self.repo.cancelar(self.actor,'qa')
        self.assertIsNotNone(r['pedido_id']);self.assertEqual(r['estado'],'aprobado')
        self.assertEqual(self.mp.expiraciones,0)
        self.assertEqual(self.db.get(m.ProductoModel,1).stock_reservado,2)
    def test_cancela_pago_pendiente_y_confirma_su_estado(self):
        self.mp.pagos=[self.pago('pending')]
        self.repo.cancelar(self.actor,'qa');self.avanzar()
        self.assertEqual(self.repo.reconciliar_cancelacion('qa')['estado'],'cancelado')
        self.assertEqual(self.mp.pagos[0]['status'],'cancelled')
    def test_estado_desconocido_no_libera(self):
        self.mp.pagos=[self.pago('unknown')]
        self.repo.cancelar(self.actor,'qa');self.avanzar()
        with self.assertLogs('electrofacil.checkout',level='ERROR'),self.assertRaises(ErrorCheckout):self.repo.reconciliar_cancelacion('qa')
        self.db.rollback();self.assertEqual(self.db.get(m.ProductoModel,1).stock_reservado,2)
    def test_aprobacion_tardia_se_registra_para_revision_sin_consumir_stock(self):
        self.repo.cancelar(self.actor,'qa');self.avanzar();self.repo.reconciliar_cancelacion('qa')
        with self.assertLogs('electrofacil.checkout',level='ERROR'):self.repo.confirmar(self.pago('approved'))
        self.assertEqual(self.i.estado,'revision');self.assertEqual(self.i.payment_id,'777')
        self.assertEqual(self.db.query(m.OrdenPedidoModel).count(),0)
        self.assertEqual(self.db.get(m.ProductoModel,1).stock_reservado,0)

    def test_worker_pausa_error_permanente_y_consulta_manual_puede_retomar(self):
        from app.adapters.outbound.eventos.cancelaciones_checkout import procesar_cancelaciones
        from app.adapters.outbound.pagos.diagnostico import fallo
        self.repo.cancelar(self.actor,'qa')
        with self.assertLogs('electrofacil.checkout',level='ERROR'):
            error=fallo('MP_COLLECTOR_MISMATCH','cancelar_checkout','Revisar pago')
        with patch('app.adapters.outbound.eventos.cancelaciones_checkout.SessionLocal',return_value=self.db),patch('app.adapters.outbound.eventos.cancelaciones_checkout.PostgresCheckout',return_value=self.repo),patch.object(self.repo,'reconciliar_cancelacion',side_effect=error):
            procesar_cancelaciones()
        self.assertEqual(self.db.get(m.IntentoCheckoutModel,'qa').estado,'revision')
        self.assertEqual(self.db.get(m.ProductoModel,1).stock_reservado,2)
        self.assertEqual(self.repo.consultar(self.actor,'qa')['estado'],'revision')
        self.assertEqual(self.repo.consultar(self.actor,'qa',revisar=True)['estado'],'cancelando')

    def test_abandono_sin_pagos_libera_sin_esperar_y_no_bloquea_carrito(self):
        respuesta=self.repo.abandonar(self.actor,'qa')
        self.assertEqual(respuesta['estado'],'cancelado')
        self.repo.abandonar(self.actor,'qa')
        self.assertEqual(self.db.get(m.ProductoModel,1).stock_reservado,0)
        self.assertEqual(self.db.get(m.FranjaRecoleccionModel,1).cupo,0)
        vista=self.repo.carritos.obtener(self.actor)
        self.assertNotIn('checkout_id',vista['carrito'])
        self.repo.carritos.agregar(self.actor,1,1)
        self.assertEqual(self.db.get(m.ItemCarritoModel,1).cantidad,3)
        self.assertEqual(self.db.query(m.MovimientoInventarioModel).count(),1)

    def test_abandono_no_cancela_pagos_registrados(self):
        for estado in ['pending','in_process','rejected']:
            self.mp.pagos=[self.pago(estado)]
            respuesta=self.repo.abandonar(self.actor,'qa')
            self.assertNotEqual(respuesta['estado'],'cancelado')
            self.assertEqual(self.db.get(m.ProductoModel,1).stock_reservado,2)
            self.assertEqual(self.mp.expiraciones,0)

    @patch('app.adapters.outbound.pagos.postgres_checkout.registrar_aviso_pedido')
    def test_abandono_con_pago_aprobado_confirma_pedido(self,aviso):
        self.mp.pagos=[self.pago('approved')]
        resultado=self.repo.abandonar(self.actor,'qa')
        self.assertIsNotNone(resultado['pedido_id'])
        self.assertEqual(self.db.get(m.ProductoModel,1).stock_reservado,2)

    def test_pago_que_aparece_al_cerrar_no_libera_reservas(self):
        with patch.object(self.mp,'pagos_cancelacion',side_effect=[[],[self.pago('pending')]]):
            respuesta=self.repo.abandonar(self.actor,'qa')
        self.assertEqual(respuesta['estado'],'pendiente')
        self.assertEqual(self.db.get(m.ProductoModel,1).stock_reservado,2)
        self.assertEqual(self.db.get(m.FranjaRecoleccionModel,1).cupo,1)

    def test_abandono_con_fallo_de_expiracion_conserva_stock_y_cupo(self):
        self.mp.falla=True
        with self.assertRaises(RuntimeError):self.repo.abandonar(self.actor,'qa')
        self.db.rollback()
        self.assertEqual(self.db.get(m.ProductoModel,1).stock_reservado,2)
        self.assertEqual(self.db.get(m.FranjaRecoleccionModel,1).cupo,1)

    @patch('app.adapters.outbound.repositories.pedido.postgres_flujo_pedido_repository.registrar_aviso_pedido')
    def test_puede_crear_pedido_fisico_despues_de_abandonar(self,aviso):
        from app.adapters.outbound.repositories.pedido.postgres_flujo_pedido_repository import PostgresFlujoPedidoRepository
        from app.adapters.outbound.seguridad.credenciales_recoleccion import CredencialesRecoleccionSeguras
        from zoneinfo import ZoneInfo
        from datetime import time
        self.repo.abandonar(self.actor,'qa')
        self.db.connection().connection.create_function('pg_advisory_xact_lock',1,lambda x:0)
        zona=ZoneInfo('America/Mexico_City');dia=datetime.now(zona).date()+timedelta(days=1)
        while dia.weekday()>4:dia+=timedelta(days=1)
        fecha=datetime.combine(dia,time(10),tzinfo=zona)
        vista=self.repo.carritos.obtener(self.actor)
        repo=PostgresFlujoPedidoRepository(self.db,CredencialesRecoleccionSeguras(os.environ['REGISTRATION_CODE_SECRET']))
        nuevo=repo.crear(self.actor,1,vista['revision'],fecha)
        self.assertIsNotNone(nuevo['id'])
        self.assertEqual(self.db.get(m.OrdenPedidoModel,nuevo['id']).metodo_pago,'fisico')

    def test_abandono_no_permite_otro_propietario(self):
        with self.assertRaises(LookupError):self.repo.abandonar(SimpleNamespace(registro=124,rol='cliente'),'qa')
        self.assertEqual(self.mp.expiraciones,0)
        self.assertEqual(self.db.get(m.ProductoModel,1).stock_reservado,2)

    def test_segunda_consulta_fallida_no_se_interpreta_como_cero_pagos(self):
        with patch.object(self.mp,'pagos_cancelacion',side_effect=[[],RuntimeError('Sin conexión')]):
            with self.assertRaises(RuntimeError):self.repo.abandonar(self.actor,'qa')
        self.db.rollback()
        self.assertEqual(self.db.get(m.ProductoModel,1).stock_reservado,2)
        self.assertEqual(self.db.get(m.FranjaRecoleccionModel,1).cupo,1)
