import asyncio
import unittest
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import patch, Mock
import test_cancelacion_checkout as fixture

from fastapi import WebSocketDisconnect
from app.adapters.inbound.api.routes.pedido import flujo_pedido_router as router
from app.adapters.outbound.eventos import cancelaciones_checkout as agenda
from app.adapters.outbound.eventos.postgres_pedidos import EscuchaPedidos
from app.domain.policies.error_checkout import ErrorCheckout
from app.infrastructure.database import models as m


class SocketTests(unittest.IsolatedAsyncioTestCase):
    async def ejecutar_socket(self, mensajes, cerrar_en=None, *, cliente=True, reembolsos=False, escucha_activa=True):
        escucha = EscuchaPedidos()
        if escucha_activa: escucha.conexion = object()
        cola = asyncio.Queue()
        for dato in mensajes: cola.put_nowait(dato)
        escucha.suscribir = Mock(return_value=cola)
        escucha.retirar = Mock()
        identidad = SimpleNamespace(registro=123, rol='cliente', sesion_id=7,
                                    expira_en=datetime.now(timezone.utc) + timedelta(hours=1))
        class Socket:
            headers = {'origin': 'https://electrofacil.test'}
            cookies = {'sesion': 'secreto'}
            app = SimpleNamespace(state=SimpleNamespace(avisos_pedidos=escucha))
            def __init__(self): self.enviados = []; self.cierre = None
            async def accept(self): pass
            async def close(self, code): self.cierre = code
            async def send_json(self, dato):
                self.enviados.append(dato)
                if dato['tipo'] == cerrar_en: raise WebSocketDisconnect()
        socket = Socket()
        def resumen(*args):
            escucha.suscribir.assert_called_once()
            return {'hasta_evento': 0, 'hay_nuevos': False}
        with patch.dict('os.environ', {'CORS_ORIGINS': 'https://electrofacil.test'}), \
             patch.object(router, 'autenticar_socket', return_value=identidad) as autenticar, \
             patch.object(router, 'estado_socket', side_effect=resumen) as estado:
            await asyncio.wait_for(router.transmitir(socket, cliente=cliente, reembolsos=reembolsos), 2)
        escucha.retirar.assert_called_once_with(cola)
        autenticar.assert_called_once_with('secreto', cliente)
        return socket, estado.call_count

    async def test_latidos_no_consultan_avisos_ni_sesiones(self):
        socket, consultas = await self.ejecutar_socket([
            {'tipo': 'actualizado', 'recurso': 'reembolsos'},
            {'tipo': 'nuevo', 'registro': 124},
            {'tipo': 'latido'}], 'latido')
        self.assertEqual(consultas, 1)  # Solo instantánea inicial, después de suscribir.
        self.assertEqual(socket.enviados[-1], {'tipo': 'latido'})

    async def test_revocacion_cierra_sin_consultar(self):
        socket, consultas = await self.ejecutar_socket([
            {'tipo': 'actualizado', 'recurso': 'sesiones', 'sesion_id': 8},
            {'tipo': 'actualizado', 'recurso': 'sesiones', 'sesion_id': 7}])
        self.assertEqual(socket.cierre, 1008)
        self.assertEqual(consultas, 1)

    async def test_perdida_de_listen_exige_nueva_conexion_autenticada(self):
        socket, consultas = await self.ejecutar_socket([{'tipo': 'sincronizar'}])
        self.assertEqual(socket.cierre, 1012)
        self.assertEqual(consultas, 1)

    async def test_stock_llega_a_cliente_y_personal_sin_consultar_avisos(self):
        for cliente in (True, False):
            with self.subTest(cliente=cliente):
                socket, consultas = await self.ejecutar_socket([
                    {'tipo': 'actualizado', 'recurso': 'stock'}, {'tipo': 'latido'},
                ], 'latido', cliente=cliente)
                self.assertTrue(socket.enviados[0]['sincronizar_stock'])
                self.assertEqual(socket.enviados[1:], [{'tipo': 'stock'}, {'tipo': 'latido'}])
                self.assertEqual(consultas, 1)

    async def test_stock_no_despierta_reembolsos_ni_se_sincroniza_sin_listen(self):
        socket, consultas = await self.ejecutar_socket([
            {'tipo': 'actualizado', 'recurso': 'stock'}, {'tipo': 'latido'},
        ], 'latido', cliente=False, reembolsos=True)
        self.assertFalse(socket.enviados[0]['sincronizar_stock'])
        self.assertEqual(socket.enviados[1:], [{'tipo': 'latido'}])
        self.assertEqual(consultas, 1)
        socket, _ = await self.ejecutar_socket([{'tipo': 'latido'}], 'latido', escucha_activa=False)
        self.assertFalse(socket.enviados[0]['sincronizar_stock'])


class RelojTests(unittest.IsolatedAsyncioTestCase):
    async def arrancar(self, respuesta):
        cambios, lista = asyncio.Event(), asyncio.Event()
        llamadas = []
        async def procesar(func):
            llamadas.append(func)
            return respuesta
        parche = patch.object(agenda.asyncio, 'to_thread', side_effect=procesar)
        parche.start(); self.addCleanup(parche.stop)
        tarea = asyncio.create_task(agenda.ciclo_cancelaciones(cambios, lista))
        self.addAsyncCleanup(self.detener, tarea)
        return cambios, lista, llamadas

    async def detener(self, tarea):
        tarea.cancel()
        try: await tarea
        except asyncio.CancelledError: pass

    async def test_sin_pendientes_no_sondea_y_recupera_al_notificar(self):
        cambios, lista, llamadas = await self.arrancar(None)
        await asyncio.sleep(0.01)
        self.assertEqual(llamadas, [])  # Primero LISTEN, después la recuperación.
        lista.set()
        await asyncio.sleep(0.02)
        self.assertEqual(len(llamadas), 1)
        await asyncio.sleep(0.02)
        self.assertEqual(len(llamadas), 1)
        cambios.set()
        await asyncio.sleep(0.02)
        self.assertEqual(len(llamadas), 2)

    async def test_notificacion_interrumpe_fecha_futura(self):
        cambios, lista, llamadas = await self.arrancar(datetime.now(timezone.utc) + timedelta(hours=1))
        lista.set()
        await asyncio.sleep(0.02)
        cambios.set()
        await asyncio.sleep(0.02)
        self.assertEqual(len(llamadas), 2)

    async def test_revisa_al_vencer_fecha_sin_usuarios(self):
        cambios, lista, llamadas = await self.arrancar(datetime.now(timezone.utc) + timedelta(seconds=0.03))
        lista.set()
        # La segunda consulta deja la agenda vacía, para evitar repetir la fecha vencida del mock.
        async def procesar(func):
            llamadas.append(func)
            return datetime.now(timezone.utc) + timedelta(seconds=0.03) if len(llamadas) == 1 else None
        with patch.object(agenda.asyncio, 'to_thread', side_effect=procesar):
            await asyncio.sleep(0.08)
        self.assertEqual(len(llamadas), 2)

    async def test_senales_internas_no_llegan_al_navegador(self):
        escucha = EscuchaPedidos()
        cola = escucha.suscribir()
        escucha.distribuir({'tipo': 'actualizado', 'recurso': 'cancelaciones_checkout'})
        self.assertTrue(escucha.cancelaciones.is_set())
        self.assertTrue(cola.empty())
        escucha.cancelaciones.clear()
        escucha.distribuir({'tipo': 'sincronizar'})
        self.assertTrue(escucha.cancelaciones.is_set())
        self.assertEqual(cola.get_nowait(), {'tipo': 'sincronizar'})


class PersistenciaTests(unittest.TestCase):
    setUp = fixture.CancelacionTests.setUp
    tearDown = fixture.CancelacionTests.tearDown

    def test_fallo_temporal_guarda_agenda_y_no_repite_antes_de_fecha(self):
        error = ErrorCheckout('Fallo temporal', {}, http_status=503, reintentable=True)
        with patch.object(self.mp, 'pagos_cancelacion', side_effect=error) as pagos:
            with self.assertRaises(ErrorCheckout): self.repo.cancelar(self.actor, 'qa')
            self.db.refresh(self.i)
            fecha1 = self.i.proxima_revision_en
            self.assertEqual(self.i.intentos_conciliacion, 1)
            self.assertGreater(fecha1, datetime.now(timezone.utc).replace(tzinfo=None))
            self.repo.reconciliar_cancelacion('qa')
            self.assertEqual(pagos.call_count, 1)
            self.i.proxima_revision_en = datetime.now(timezone.utc) - timedelta(seconds=1)
            self.db.commit()
            with self.assertRaises(ErrorCheckout): self.repo.reconciliar_cancelacion('qa')
            self.db.refresh(self.i)
            self.assertEqual(self.i.intentos_conciliacion, 2)
            self.assertGreater(self.i.proxima_revision_en, fecha1 + timedelta(seconds=10))
        self.assertEqual(self.db.get(m.ProductoModel, 1).stock_reservado, 2)

    def test_error_permanente_pausa_sin_fecha(self):
        error = ErrorCheckout('Discrepancia', {}, http_status=409, reintentable=False)
        with patch.object(self.mp, 'pagos_cancelacion', side_effect=error):
            with self.assertRaises(ErrorCheckout): self.repo.cancelar(self.actor, 'qa')
        self.db.refresh(self.i)
        self.assertEqual(self.i.estado, 'revision')
        self.assertIsNone(self.i.proxima_revision_en)
        self.assertEqual(self.db.get(m.ProductoModel, 1).stock_reservado, 2)

    def test_recuperacion_ignora_futuros_y_devuelve_la_fecha_persistida(self):
        self.repo.cancelar(self.actor, 'qa')
        fecha = self.i.proxima_revision_en
        with patch.object(agenda, 'SessionLocal', return_value=self.db), \
             patch.object(agenda, 'PostgresCheckout') as repo:
            siguiente = agenda.procesar_cancelaciones()
        repo.assert_not_called()
        self.assertEqual(siguiente.replace(tzinfo=None), fecha.replace(tzinfo=None))

    def test_cancelacion_resuelta_quita_agenda(self):
        self.repo.cancelar(self.actor, 'qa')
        fixture.CancelacionTests.avanzar(self)
        self.repo.reconciliar_cancelacion('qa')
        self.assertIsNone(self.i.proxima_revision_en)
