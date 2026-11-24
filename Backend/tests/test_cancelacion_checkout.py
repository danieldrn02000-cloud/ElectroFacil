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
        self.i.cancelacion_solicitada_en=datetime.now(timezone.utc)-timedelta(seconds=61)
        self.i.proxima_revision_en=datetime.now(timezone.utc)-timedelta(seconds=1);self.db.commit()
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
        self.avanzar()
        with self.assertLogs('electrofacil.checkout',level='ERROR'):
            error=fallo('MP_COLLECTOR_MISMATCH','cancelar_checkout','Revisar pago')
        with patch('app.adapters.outbound.eventos.cancelaciones_checkout.SessionLocal',return_value=self.db),patch('app.adapters.outbound.eventos.cancelaciones_checkout.PostgresCheckout',return_value=self.repo),patch.object(self.repo,'reconciliar_cancelacion',side_effect=error):
            procesar_cancelaciones()
        self.assertEqual(self.db.get(m.IntentoCheckoutModel,'qa').estado,'revision')
        self.assertEqual(self.db.get(m.ProductoModel,1).stock_reservado,2)
        self.assertEqual(self.repo.consultar(self.actor,'qa')['estado'],'revision')
        self.assertEqual(self.repo.consultar(self.actor,'qa',revisar=True)['estado'],'cancelado')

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
        correo=self.db.query(m.NotificacionModel).filter_by(tipo='pedido_creado').one()
        self.assertEqual(correo.contexto['pedido'],nuevo['id'])
        self.assertEqual((correo.estado,correo.intentos),('pendiente',0))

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

    def preparar_pedido_existente(self):
        # La reserva de la fixture pasa a pertenecer a un pedido físico ya creado.
        self.i.estado='cancelado'; self.i.reservas_liberadas_en=datetime.now(timezone.utc)
        pedido=m.OrdenPedidoModel(registro_usuario=123,carrito_id=1,franja_id=1,
            fecha_programada=datetime.now(timezone.utc)+timedelta(days=1),total=Decimal('24'),
            metodo_pago='fisico',estado_pedido='pendiente',estado_pago='pendiente',clave_idempotencia='fisico-qa')
        self.db.add(pedido);self.db.flush()
        self.db.add(m.DetallePedidoModel(orden_pedido_id=pedido.id,producto_id=1,cantidad=2,
            precio_unitario=Decimal('12'),nombre_producto='QA',activo=True,listo=False))
        self.db.get(m.CarritoModel,1).estado=False
        self.db.commit()
        with patch.object(self.mp,'crear',create=True,return_value={'id':'pref2','init_point':'https://www.mercadopago.com.mx/qa2'}):
            intento=self.repo.iniciar_pedido(self.actor,pedido.id)
        return pedido,self.db.get(m.IntentoCheckoutModel,intento['id'])

    def test_iniciar_pago_existente_no_cambia_metodo_ni_duplica_reservas(self):
        pedido,intento=self.preparar_pedido_existente()
        self.assertEqual(pedido.metodo_pago,'fisico')
        self.assertEqual(pedido.estado_pago,'pendiente')
        self.assertEqual(self.db.get(m.ProductoModel,1).stock_reservado,2)
        self.assertEqual(self.db.get(m.FranjaRecoleccionModel,1).cupo,1)
        self.assertEqual(self.repo.iniciar_pedido(self.actor,pedido.id)['id'],intento.id)
        self.assertEqual(self.db.query(m.MovimientoInventarioModel).count(),0)

    @patch('app.adapters.outbound.pagos.pago_pedido_existente.notificar_pedidos')
    def test_pago_aprobado_cambia_pedido_existente_una_sola_vez(self,notificar):
        pedido,intento=self.preparar_pedido_existente()
        pago={**self.pago('approved'),'external_reference':intento.id}
        self.repo.confirmar(pago);self.repo.confirmar(pago)
        self.db.refresh(pedido)
        self.assertEqual((pedido.metodo_pago,pedido.estado_pago),('virtual','finalizado'))
        self.assertEqual(self.db.query(m.OrdenPedidoModel).count(),1)
        self.assertEqual(self.db.query(m.PagoVirtualModel).count(),1)
        self.assertEqual(self.db.query(m.EventoPagoModel).filter_by(accion='pago_aprobado').count(),1)
        self.assertEqual(self.db.get(m.ProductoModel,1).stock_reservado,2)
        self.assertEqual(self.db.get(m.FranjaRecoleccionModel,1).cupo,1)

    def test_pago_rechazado_conserva_metodo_y_puede_volver_a_mostrador(self):
        pedido,intento=self.preparar_pedido_existente()
        pago={**self.pago('rejected'),'external_reference':intento.id}
        self.mp.pagos=[pago];self.repo.confirmar(pago)
        self.assertEqual(self.repo.publico(intento)['estado'],'fallido')
        resultado=self.repo.cambiar_a_mostrador(self.actor,intento.id)
        self.assertEqual(resultado['pedido_mostrador_id'],pedido.id)
        self.assertEqual(pedido.metodo_pago,'fisico')
        self.assertEqual(self.db.get(m.ProductoModel,1).stock_reservado,2)
        self.assertEqual(self.db.get(m.FranjaRecoleccionModel,1).cupo,1)

    def test_abandonar_pago_existente_sin_cobro_conserva_pedido(self):
        pedido,intento=self.preparar_pedido_existente()
        resultado=self.repo.abandonar(self.actor,intento.id)
        self.assertEqual(resultado['estado'],'cancelado')
        self.assertEqual(pedido.metodo_pago,'fisico')
        self.assertEqual(self.db.get(m.ProductoModel,1).stock_reservado,2)
        self.assertEqual(self.db.get(m.FranjaRecoleccionModel,1).cupo,1)

    def test_no_cambia_a_mostrador_si_pago_sigue_pendiente(self):
        pedido,intento=self.preparar_pedido_existente()
        self.mp.pagos=[{**self.pago('pending'),'external_reference':intento.id}]
        resultado=self.repo.cambiar_a_mostrador(self.actor,intento.id)
        self.assertNotIn('pedido_mostrador_id',resultado)
        self.assertEqual(pedido.metodo_pago,'fisico')
        from app.adapters.outbound.pagos.pago_pedido_existente import verificar_sin_pago_en_curso
        with self.assertRaises(ValueError):verificar_sin_pago_en_curso(self.db,pedido)

    def test_no_inicia_pago_ajeno_o_pedido_ya_pagado(self):
        pedido,intento=self.preparar_pedido_existente()
        with self.assertRaises(LookupError):self.repo.iniciar_pedido(SimpleNamespace(registro=124,rol='cliente'),pedido.id)
        self.db.rollback()
        pedido.metodo_pago='virtual';pedido.estado_pago='finalizado';self.db.commit()
        with self.assertRaises(ValueError):self.repo.iniciar_pedido(self.actor,pedido.id)

    def test_aprobacion_despues_de_cancelar_intento_existente_requiere_revision(self):
        pedido,intento=self.preparar_pedido_existente()
        self.repo.abandonar(self.actor,intento.id)
        with self.assertLogs('electrofacil.checkout',level='ERROR'):
            self.repo.confirmar({**self.pago('approved'),'external_reference':intento.id})
        self.assertEqual(self.db.get(m.IntentoCheckoutModel,intento.id).estado,'revision')
        self.assertEqual(pedido.metodo_pago,'fisico')
        self.assertEqual(self.db.query(m.PagoVirtualModel).filter_by(status='approved').count(),1)

    @patch('app.adapters.outbound.repositories.pedido.postgres_flujo_pedido_repository.registrar_aviso_pedido')
    def test_rechazo_checkout_inicial_permite_crear_pedido_mostrador(self,aviso):
        from app.domain.policies.horarios_recoleccion import ZONA
        from datetime import time
        dia=datetime.now(ZONA).date()+timedelta(days=1)
        while dia.weekday()>4:dia+=timedelta(days=1)
        fecha=datetime.combine(dia,time(10),tzinfo=ZONA)
        self.i.fecha_programada=fecha;self.db.commit()
        self.mp.pagos=[self.pago('rejected')]
        self.db.connection().connection.create_function('pg_advisory_xact_lock',1,lambda x:0)
        # SQLite pierde tzinfo al leer TIMESTAMP; PostgreSQL conserva el offset.
        from app.domain.policies.pedido_programado import validar_fecha
        with patch('app.adapters.outbound.repositories.pedido.postgres_flujo_pedido_repository.validar_fecha',return_value=validar_fecha(fecha)):
            resultado=self.repo.cambiar_a_mostrador(self.actor,'qa')
        pedido=self.db.get(m.OrdenPedidoModel,resultado['pedido_mostrador_id'])
        self.assertEqual((pedido.metodo_pago,pedido.estado_pago),('fisico','pendiente'))
        self.assertEqual(self.db.get(m.ProductoModel,1).stock_reservado,2)
        self.assertEqual(self.db.query(m.PagoVirtualModel).filter_by(status='rejected').count(),1)
        self.assertEqual(self.db.query(m.OrdenPedidoModel).count(),1)
        # Repetir la solicitud no crea otro pedido ni libera su reserva.
        self.assertEqual(self.repo.cambiar_a_mostrador(self.actor,'qa')['pedido_mostrador_id'],pedido.id)
        self.assertEqual(self.db.get(m.ProductoModel,1).stock_reservado,2)

    @patch('app.adapters.outbound.pagos.postgres_checkout.registrar_aviso_pedido')
    def test_no_convierte_a_mostrador_si_pago_inicial_ya_fue_aprobado(self,aviso):
        self.mp.pagos=[self.pago('approved')]
        resultado=self.repo.cambiar_a_mostrador(self.actor,'qa')
        self.assertIsNotNone(resultado['pedido_id'])
        self.assertNotIn('pedido_mostrador_id',resultado)
        self.assertEqual(self.db.get(m.OrdenPedidoModel,resultado['pedido_id']).metodo_pago,'virtual')
