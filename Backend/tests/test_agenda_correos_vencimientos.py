import asyncio
import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import patch
import test_cancelacion_checkout as soporte
from sqlalchemy.orm import Session
from app.infrastructure.database import models as m
from app.domain.policies.correos_pedido import siguiente_recordatorio
from app.domain.policies.formato_fecha import formatear_fecha
from app.domain.policies.vencimiento_pedido import siguiente_vencimiento
from app.adapters.outbound.eventos import postgres_pedidos as eventos
from app.adapters.outbound.eventos import reloj_agenda as reloj
from app.adapters.outbound.eventos.correos_pedidos import encolar_correo, encolar_pedido_creado, procesar_correos
from app.adapters.outbound.eventos.correos_pagos import procesar_correos_pagos
from app.adapters.outbound.eventos.agenda_correos import siguiente_correo


class PoliticaAgendaTests(unittest.TestCase):
    def setUp(self):
        self.inicio=datetime(2026,11,23,17,3,tzinfo=timezone.utc)
        self.p=SimpleNamespace(estado_pedido='listo',listo_en=self.inicio,fecha_programada=self.inicio,
            limite_retiro=self.inicio+timedelta(days=1),limite_prorroga=self.inicio+timedelta(days=2),
            entregado_en=None,cancelado_en=None)

    def test_siguiente_recordatorio_cortes_y_falta_de_futuros(self):
        for horas,esperado in [(0,1),(1,24),(25,46),(46,None),(49,None)]:
            fecha=siguiente_recordatorio(self.p,self.inicio+timedelta(hours=horas))
            self.assertEqual(fecha,self.inicio+timedelta(hours=esperado) if esperado is not None else None)
        self.p.estado_pedido='cancelado'
        self.assertIsNone(siguiente_recordatorio(self.p,self.inicio))

    def test_vencimientos_al_siguiente_multiplo_de_diez(self):
        for minuto,segundo,esperado in [(0,0,0),(3,0,10),(10,0,10),(10,1,20),(59,0,60)]:
            limite=self.inicio.replace(minute=minuto,second=segundo)
            self.p.limite_retiro=limite
            self.p.limite_prorroga=limite+timedelta(days=1)
            fecha=siguiente_vencimiento(self.p)
            self.assertEqual(fecha,limite.replace(minute=0,second=0)+timedelta(minutes=esperado))
        self.p.estado_pedido='prorroga'
        self.assertGreater(siguiente_vencimiento(self.p),self.p.limite_retiro)
        self.p.entregado_en=self.inicio
        self.assertIsNone(siguiente_vencimiento(self.p))


class CorreosAgendaTests(unittest.TestCase):
    setUp=soporte.CancelacionTests.setUp
    tearDown=soporte.CancelacionTests.tearDown

    def crear_pedido(self):
        self.ahora=datetime.now(timezone.utc).replace(microsecond=0)
        p=m.OrdenPedidoModel(id=1,registro_usuario=123,metodo_pago='fisico',total=24,
            estado_pedido='listo',estado_pago='pendiente',clave_idempotencia='agenda-qa',
            fecha_programada=self.ahora,listo_en=self.ahora,limite_retiro=self.ahora+timedelta(days=1),
            limite_prorroga=self.ahora+timedelta(days=2))
        self.db.add(p);self.db.flush()
        encolar_correo(self.db,p,self.ahora);self.db.commit()
        return p

    def test_guarda_proxima_fecha_y_envia_solo_cuando_corresponde(self):
        p=self.crear_pedido()
        correo=SimpleNamespace(enviar_pedido=lambda *args:None)
        fabrica=lambda:Session(self.engine)
        procesar_correos(fabrica,correo,ahora=self.ahora)
        procesar_correos(fabrica,correo,ahora=self.ahora+timedelta(minutes=59))
        self.db.expire_all()
        self.assertEqual(self.db.query(m.NotificacionModel).count(),1)
        self.assertEqual(p.proximo_recordatorio_en.replace(tzinfo=timezone.utc),self.ahora+timedelta(hours=1))
        procesar_correos(fabrica,correo,ahora=self.ahora+timedelta(hours=1))
        self.db.expire_all()
        self.assertEqual(self.db.query(m.NotificacionModel).count(),2)
        self.assertEqual(p.proximo_recordatorio_en.replace(tzinfo=timezone.utc),self.ahora+timedelta(hours=24))

    def test_recordatorio_encolado_envia_el_limite_actualizado(self):
        pedido = self.crear_pedido()
        fecha_anterior = formatear_fecha(self.ahora + timedelta(days=2))
        fecha_nueva = self.ahora + timedelta(days=3)
        pedido.limite_prorroga = fecha_nueva
        self.db.commit()

        enviados = []
        correo = SimpleNamespace(enviar_pedido=lambda *datos: enviados.append(datos))
        procesar_correos(lambda: Session(self.engine), correo, ahora=self.ahora)

        self.assertEqual(len(enviados), 1)
        self.assertIn(formatear_fecha(fecha_nueva), enviados[0][2])
        self.assertNotIn(fecha_anterior, enviados[0][2])

    def test_reinicio_recupera_solo_el_recordatorio_vigente(self):
        p=self.crear_pedido()
        enviados=[]
        correo=SimpleNamespace(enviar_pedido=lambda *datos:enviados.append(datos))
        procesar_correos(lambda:Session(self.engine),correo,ahora=self.ahora+timedelta(hours=25))
        self.assertEqual(len(enviados),1)
        self.assertIn('prórroga',enviados[0][1])
        self.db.expire_all()
        anterior=self.db.query(m.NotificacionModel).filter(m.NotificacionModel.clave_evento.endswith(':listo')).one()
        self.assertEqual((anterior.estado,anterior.intentos),('fallido',5))
        self.assertEqual(p.proximo_recordatorio_en.replace(tzinfo=timezone.utc),self.ahora+timedelta(hours=46))

    def test_confirmacion_y_recordatorios_muestran_los_detalles_guardados_del_pedido(self):
        pedido = self.crear_pedido()
        pedido.total = Decimal('8.35')
        self.db.add_all([
            m.DetallePedidoModel(orden_pedido_id=pedido.id, producto_id=1,
                nombre_producto='LED amarillo', cantidad=3, precio_unitario=Decimal('2.35'), activo=True),
            m.DetallePedidoModel(orden_pedido_id=pedido.id, producto_id=1,
                nombre_producto='Resistencia', cantidad=2, precio_unitario=Decimal('0.65'), activo=True),
            m.DetallePedidoModel(orden_pedido_id=pedido.id, producto_id=1,
                nombre_producto='Artículo retirado', cantidad=1, precio_unitario=Decimal('1.00'), activo=False),
        ])
        encolar_pedido_creado(self.db, pedido)
        self.db.commit()

        enviados = []
        correo = SimpleNamespace(enviar_pedido=lambda *datos: enviados.append(datos))
        for horas in (0, 1, 24, 46):
            procesar_correos(lambda: Session(self.engine), correo, ahora=self.ahora + timedelta(hours=horas))

        self.assertEqual(len(enviados), 5)
        self.assertEqual(sum(clave.startswith('correo-pedido-creado:') for _, _, _, clave in enviados), 1)
        for _, asunto, texto, _ in enviados:
            with self.subTest(asunto=asunto):
                self.assertEqual(texto.count('Productos del pedido:'), 1)
                self.assertIn('- LED amarillo | Cantidad: 3 | Subtotal: $7.05 MXN', texto)
                self.assertIn('- Resistencia | Cantidad: 2 | Subtotal: $1.30 MXN', texto)
                self.assertNotIn('Artículo retirado', texto)

    def test_reintentos_persistidos_no_envian_antes_y_reutilizan_clave(self):
        self.crear_pedido()
        n=self.db.query(m.NotificacionModel).one()
        n.tipo='pago_aprobado';self.db.commit()
        enviados=[]
        def enviar(*datos):
            enviados.append(datos)
            if len(enviados)==1:raise ConnectionError('Fallo simulado')
        correo=SimpleNamespace(enviar_pedido=enviar)
        fabrica=lambda:Session(self.engine)
        procesar_correos_pagos(fabrica,correo,ahora=self.ahora)
        self.db.expire_all()
        self.assertEqual(siguiente_correo(self.db,self.ahora),self.ahora+timedelta(minutes=1))
        procesar_correos_pagos(fabrica,correo,ahora=self.ahora+timedelta(seconds=59))
        self.assertEqual(len(enviados),1)
        procesar_correos_pagos(fabrica,correo,ahora=self.ahora+timedelta(minutes=1))
        self.db.expire_all()
        self.assertEqual(enviados[0],enviados[1])
        self.assertIsNone(siguiente_correo(self.db,self.ahora))

    def test_vencimientos_recuperan_ultima_franja_y_no_se_adelantan(self):
        ahora=datetime(2026,11,23,17,3,tzinfo=timezone.utc)
        p=self.crear_pedido();p.proximo_vencimiento_en=ahora-timedelta(hours=1);self.db.commit()
        with patch.object(eventos,'SessionLocal',side_effect=lambda:Session(self.engine)),patch.object(eventos,'revisar_vencimientos') as revisar:
            siguiente=eventos.procesar_agenda_vencimientos(ahora)
            revisar.assert_not_called()
            self.assertEqual(siguiente,ahora.replace(minute=10))
            self.assertEqual(eventos.procesar_agenda_vencimientos(ahora.replace(minute=13)),ahora.replace(minute=20))
            eventos.procesar_agenda_vencimientos(ahora,recuperar=True)
            self.assertEqual(revisar.call_args.args[0],ahora.replace(minute=0))
            eventos.procesar_agenda_vencimientos(ahora.replace(minute=20))
            self.assertEqual(revisar.call_args.args[0],ahora.replace(minute=20))


class RelojAgendaTests(unittest.IsolatedAsyncioTestCase):
    async def test_espera_listen_no_sondea_vacia_y_se_despierta_al_cambiar(self):
        lista,cambios=asyncio.Event(),asyncio.Event()
        consultas=[]
        async def procesar(func):consultas.append(func);return None
        with patch.object(reloj.asyncio,'to_thread',side_effect=procesar):
            tarea=asyncio.create_task(reloj.ejecutar_agenda(lambda:None,cambios,lista))
            try:
                await asyncio.sleep(0.01);self.assertEqual(len(consultas),0)
                lista.set();await asyncio.sleep(0.02);self.assertEqual(len(consultas),1)
                await asyncio.sleep(0.02);self.assertEqual(len(consultas),1)
                cambios.set();await asyncio.sleep(0.02);self.assertEqual(len(consultas),2)
            finally:
                tarea.cancel()
                with self.assertRaises(asyncio.CancelledError):await tarea

    async def test_eventos_de_agenda_son_internos_y_reconexion_recupera_todas(self):
        escucha=eventos.EscuchaPedidos();cola=escucha.suscribir()
        for recurso,senal in [('agenda_correos',escucha.correos),('agenda_vencimientos',escucha.vencimientos)]:
            escucha.distribuir({'tipo':'actualizado','recurso':recurso})
            self.assertTrue(senal.is_set());self.assertTrue(cola.empty());senal.clear()
        escucha.distribuir({'tipo':'sincronizar'})
        self.assertTrue(escucha.correos.is_set());self.assertTrue(escucha.vencimientos.is_set())
        self.assertTrue(escucha.recuperar_vencimientos.is_set())

    async def test_espera_la_fecha_y_recupera_al_vencer_sin_usuarios(self):
        lista,cambios=asyncio.Event(),asyncio.Event()
        lista.set();consultas=[]
        async def procesar(func):
            consultas.append(func)
            return datetime.now(timezone.utc)+timedelta(seconds=1) if len(consultas)==1 else None
        with patch.object(reloj.asyncio,'to_thread',side_effect=procesar):
            tarea=asyncio.create_task(reloj.ejecutar_agenda(lambda:None,cambios,lista))
            try:
                await asyncio.sleep(0.02);self.assertEqual(len(consultas),1)
                await asyncio.sleep(1.05);self.assertEqual(len(consultas),2)
            finally:
                tarea.cancel()
                with self.assertRaises(asyncio.CancelledError):await tarea
