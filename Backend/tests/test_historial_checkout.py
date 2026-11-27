import unittest
from datetime import datetime, time, timedelta, timezone
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import patch
from sqlalchemy.orm import Session
from app.infrastructure.database import models as m
from app.adapters.outbound.eventos.correos_pagos import procesar_correos_pagos
from app.adapters.outbound.consultas.postgres_lecturas_repository import PostgresLecturasRepository
from app.adapters.outbound.repositories.pedido.postgres_avisos_cliente_repository import PostgresAvisosClienteRepository
from app.adapters.outbound.eventos.postgres_notificaciones import registrar_aviso_pedido
from app.domain.policies.horarios_recoleccion import ZONA
import test_cancelacion_checkout as soporte


class HistorialCheckoutTests(unittest.TestCase):
    setUp=soporte.CancelacionTests.setUp
    tearDown=soporte.CancelacionTests.tearDown
    pago=soporte.CancelacionTests.pago
    preparar_pedido_existente=soporte.CancelacionTests.preparar_pedido_existente

    def test_rechazados_no_crean_pedido_y_son_visibles_solo_al_propietario(self):
        self.repo.confirmar(self.pago('rejected'));self.repo.confirmar(self.pago('rejected'))
        self.assertEqual(self.db.query(m.OrdenPedidoModel).count(),0)
        self.assertEqual(self.db.query(m.PagoVirtualModel).count(),1)
        self.assertEqual(self.db.query(m.EventoPagoModel).count(),1)
        self.assertEqual(self.db.query(m.NotificacionModel).count(),0)
        lectura=PostgresLecturasRepository(self.db)
        self.assertEqual(len(lectura.listar('pagos',123,'cliente',100,0)),1)
        self.assertEqual(lectura.listar('pagos',124,'cliente',100,0),[])

    @patch('app.adapters.outbound.pagos.postgres_checkout.registrar_aviso_pedido')
    def test_consulta_guarda_cada_pago_incluso_si_la_lista_contiene_aprobado(self,aviso):
        self.mp.pagos=[self.pago('approved'),{**self.pago('rejected'),'id':776}]
        resultado=self.repo.consultar(self.actor,'qa')
        self.assertIsNotNone(resultado['pedido_id'])
        self.assertEqual(self.db.query(m.PagoVirtualModel).count(),2)
        self.assertEqual({e.status for e in self.db.query(m.EventoPagoModel)}, {'approved','rejected'})
        self.assertEqual(self.db.query(m.OrdenPedidoModel).count(),1)

    @patch('app.adapters.outbound.pagos.postgres_checkout.registrar_aviso_pedido')
    def test_transiciones_y_webhooks_repetidos_no_duplican_pago_evento_ni_correo(self,aviso):
        self.repo.confirmar(self.pago('pending'))
        self.repo.confirmar(self.pago('approved'));self.repo.confirmar(self.pago('approved'))
        self.repo.confirmar(self.pago('pending'))
        self.assertEqual(self.db.query(m.PagoVirtualModel).count(),1)
        self.assertEqual(self.db.query(m.PagoVirtualModel).one().status,'approved')
        self.assertEqual(self.db.query(m.EventoPagoModel).count(),2)
        self.assertEqual(self.db.query(m.NotificacionModel).count(),1)
        correo=self.db.query(m.NotificacionModel).one()
        self.assertEqual(correo.destinatario,'123@example.test')
        self.assertEqual(correo.contexto['importe'],'24.00')
        self.assertEqual(correo.contexto['cantidad'],2)
        self.assertIn('$24.00 MXN',correo.contexto['texto'])
        self.assertIn('componentes solicitados: 2',correo.contexto['texto'])

    def test_correo_usa_suma_de_unidades_y_no_numero_de_productos(self):
        from app.adapters.outbound.eventos.correos_pagos import encolar_pago_aprobado
        self.i.items=[{'cantidad':3},{'cantidad':2}]
        encolar_pago_aprobado(self.db,self.i,self.pago('approved'));self.db.commit()
        self.assertEqual(self.db.query(m.NotificacionModel).one().contexto['cantidad'],5)

    @patch('app.adapters.outbound.pagos.pago_pedido_existente.notificar_pedidos')
    def test_pago_pedido_existente_tambien_encola_correo_y_registra_inicio(self,notificar):
        pedido,intento=self.preparar_pedido_existente()
        self.repo.confirmar({**self.pago('approved'),'external_reference':intento.id})
        self.assertEqual(self.db.query(m.NotificacionModel).filter_by(tipo='pago_aprobado').count(),1)
        self.assertEqual(self.db.query(m.EventoPagoModel).filter_by(accion='checkout_iniciado').count(),1)
        self.assertEqual(self.db.query(m.OrdenPedidoModel).count(),1)

    @patch('app.adapters.outbound.pagos.postgres_checkout.registrar_aviso_pedido')
    def test_fallo_de_correo_no_revierte_pago_y_reintento_conserva_contenido_y_clave(self,aviso):
        self.repo.confirmar(self.pago('approved'))
        class Correo:
            fallar=True
            def __init__(self):self.envios=[]
            def enviar_pedido(self,*datos):
                self.envios.append(datos)
                if self.fallar:raise ConnectionError('Sin conexión')
        correo=Correo();fabrica=lambda:Session(self.engine)
        with self.assertLogs('app.adapters.outbound.eventos.correos_pagos',level='WARNING'):
            procesar_correos_pagos(fabrica,correo)
        correo.fallar=False
        ahora=datetime.now(timezone.utc)+timedelta(minutes=2)
        procesar_correos_pagos(fabrica,correo,ahora=ahora);procesar_correos_pagos(fabrica,correo,ahora=ahora)
        self.db.expire_all()
        self.assertEqual(self.db.query(m.NotificacionModel).one().estado,'enviado')
        self.assertEqual(correo.envios[0],correo.envios[1])
        self.assertIn('- QA | Cantidad: 2 | Subtotal: $24.00 MXN', correo.envios[0][2])
        self.assertEqual(correo.envios[0][2].count('Productos del pedido:'), 1)
        self.assertEqual(len(correo.envios),2)
        self.assertEqual(self.db.query(m.OrdenPedidoModel).one().estado_pago,'finalizado')

    def test_cancelacion_avisa_al_cliente_tras_volver_y_no_se_confunde_con_listo(self):
        pedido,intento=self.preparar_pedido_existente()
        self.db.add(m.AvisoPedidoListoModel(pedido_id=pedido.id,registro_usuario=123,tipo='listo',visto=False))
        pedido.estado_pedido='cancelado'
        self.db.connection().connection.create_function('pg_advisory_xact_lock',1,lambda x:0)
        self.db.connection().connection.create_function('pg_notify',2,lambda *x:0)
        registrar_aviso_pedido(self.db,pedido,'cancelado');self.db.commit()
        repo=PostgresAvisosClienteRepository(self.db)
        estado=repo.estado(123)
        self.assertTrue(estado['hay_nuevos']);self.assertFalse(estado['hay_listos'])
        self.assertEqual([a['tipo'] for a in estado['avisos']],['cancelado'])
        self.assertFalse(repo.estado(124)['hay_nuevos'])
        self.assertFalse(repo.reconocer(123,estado['hasta_evento'])['hay_nuevos'])

    def preparar_inicio_carrito(self):
        self.repo.abandonar(self.actor,'qa')
        dia=datetime.now(ZONA).date()+timedelta(days=1)
        while dia.weekday()>4:dia+=timedelta(days=1)
        fecha=datetime.combine(dia,time(10),tzinfo=ZONA)
        self.db.connection().connection.create_function('pg_advisory_xact_lock',1,lambda x:0)
        return fecha

    def test_inicio_queda_registrado_aunque_falle_abrir_la_pasarela(self):
        fecha = self.preparar_inicio_carrito()
        vista=self.repo.carritos.obtener(self.actor)
        solicitud=SimpleNamespace(carrito_id=1,revision=vista['revision'],fecha_programada=fecha,total=Decimal('28.84'))
        with patch.object(self.mp,'crear',create=True,side_effect=RuntimeError('Sin conexión')):
            with self.assertRaises(RuntimeError):self.repo.iniciar(self.actor,solicitud)
        self.db.rollback()
        evento=self.db.query(m.EventoPagoModel).filter_by(accion='checkout_iniciado').one()
        self.assertIsNone(evento.pago_id)
        self.assertEqual(str(evento.importe),'28.84')
        with patch.object(self.mp,'crear',create=True,return_value={'id':'pref2','init_point':'https://www.mercadopago.com.mx/qa2'}):
            self.repo.iniciar(self.actor,solicitud)
        self.assertEqual(self.db.query(m.EventoPagoModel).filter_by(accion='checkout_iniciado').count(),1)

    @patch('app.adapters.outbound.pagos.postgres_checkout.registrar_aviso_pedido')
    def test_minimo_y_total_confirmado_se_validan_antes_de_reservar(self, aviso):
        fecha = self.preparar_inicio_carrito()
        self.db.get(m.ItemCarritoModel, 1).cantidad = 1
        self.db.get(m.ProductoModel, 1).precio = Decimal('9.99')
        self.db.commit()
        vista = self.repo.carritos.obtener(self.actor)
        self.assertIsNone(vista['pago_en_linea']['total'])
        solicitud = SimpleNamespace(carrito_id=1, revision=vista['revision'], fecha_programada=fecha, total=Decimal('14.34'))
        with self.assertRaisesRegex(ValueError, 'mínimo.*10.00'):
            self.repo.iniciar(self.actor, solicitud)
        self.db.rollback()

        self.db.get(m.ProductoModel, 1).precio = Decimal('10.00')
        self.db.commit()
        vista = self.repo.carritos.obtener(self.actor)
        self.assertEqual(vista['pago_en_linea'], {'minimo': '10.00', 'comision': '4.35', 'total': '14.35'})
        solicitud.revision = vista['revision']
        with self.assertRaisesRegex(ValueError, 'total del pago en línea cambió'):
            self.repo.iniciar(self.actor, solicitud)
        self.db.rollback()
        self.assertEqual(self.db.get(m.ProductoModel, 1).stock_reservado, 0)
        self.assertEqual(self.db.query(m.IntentoCheckoutModel).count(), 1)

        solicitud.total = Decimal('14.35')
        with patch.object(self.mp, 'crear', create=True, return_value={'id':'pref', 'init_point':'https://www.mercadopago.com.mx/qa'}):
            intento = self.repo.iniciar(self.actor, solicitud)
        self.repo.confirmar({**self.pago('approved'), 'external_reference':intento['id'], 'transaction_amount':14.35})
        self.assertEqual(self.db.query(m.OrdenPedidoModel).one().total, Decimal('14.35'))
        self.assertEqual(self.db.query(m.DetallePedidoModel).one().precio_unitario, Decimal('10.00'))

    @patch('app.adapters.outbound.pagos.postgres_checkout.registrar_aviso_pedido')
    def test_correo_detiene_reintentos_despues_de_cinco_fallos(self,aviso):
        self.repo.confirmar(self.pago('approved'))
        class Correo:
            def __init__(self):self.intentos=0
            def enviar_pedido(self,*datos):
                self.intentos+=1
                raise ConnectionError('Sin conexión')
        correo=Correo()
        with self.assertLogs('app.adapters.outbound.eventos.correos_pagos',level='WARNING'):
            for i in range(7):procesar_correos_pagos(lambda:Session(self.engine),correo,ahora=datetime.now(timezone.utc)+timedelta(hours=i))
        self.assertEqual(correo.intentos,5)
