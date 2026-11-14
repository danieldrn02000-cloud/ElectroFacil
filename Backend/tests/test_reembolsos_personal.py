import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4
from pydantic import ValidationError
from sqlalchemy.orm import Session
import test_cancelacion_checkout as fixture
from app.infrastructure.database import models as m
from app.adapters.outbound.repositories.pago.postgres_reembolso_personal_repository import PostgresReembolsoPersonalRepository
from app.adapters.outbound.repositories.pago.postgres_reembolso_cliente_repository import PostgresReembolsoClienteRepository
from app.adapters.outbound.repositories.pago.postgres_avisos_reembolso_repository import PostgresAvisosReembolsoRepository
from app.application.use_cases.pago.GestionarReembolsoPersonal import GestionarReembolsoPersonal
from app.application.use_cases.pago.GestionarReembolsoCliente import GestionarReembolsoCliente
from app.adapters.outbound.eventos.correos_reembolsos import procesar_correos_reembolsos
from app.adapters.inbound.api.routes.pago.reembolso_personal_router import DecisionRequest

# SQLite y proveedor ficticio: no se simulan los bloqueos de PostgreSQL ni se envían correos reales.
class ReembolsoPersonalTests(unittest.TestCase):
    def setUp(self):
        fixture.CancelacionTests.setUp(self)
        self.staff = SimpleNamespace(registro=125, rol='trabajador')
        self.db.add(m.UsuarioModel(registro=125,nombre='Personal',apellidos='QA',correo='personal@example.test',password_hash='qa',rol='trabajador',estado='activo'))
        self.db.add(m.OrdenPedidoModel(id=1,registro_usuario=123,metodo_pago='fisico',total=24,estado_pedido='finalizado',estado_pago='finalizado',entregado_en=datetime.now(timezone.utc),clave_idempotencia='pedido-qa'))
        self.db.flush()
        self.db.add(m.DetallePedidoModel(id=1,orden_pedido_id=1,producto_id=1,cantidad=2,precio_unitario=12,nombre_producto='Producto histórico',activo=True,listo=True))
        self.db.add(m.ReembolsoModel(id=1,pedido_id=1,detalle_pedido_id=1,importe=24,motivo='Producto que no enciende',estado_solicitud='pendiente',metodo_devolucion='efectivo',clave_idempotencia=uuid4()))
        self.db.commit()
        self.uc = GestionarReembolsoPersonal(PostgresReembolsoPersonalRepository(self.db))
        parche=patch('app.adapters.outbound.repositories.pago.postgres_reembolso_personal_repository.notificar_reembolsos')
        self.senal=parche.start();self.addCleanup(parche.stop)
    def tearDown(self):fixture.CancelacionTests.tearDown(self)
    def aprobar(self):return self.uc.decidir(self.staff,1,'aprobado',efectivo_entregado=True)

    def test_efectivo_exige_confirmacion_y_registra_fecha_revisor_y_correo(self):
        with self.assertRaises(ValueError):self.uc.decidir(self.staff,1,'aprobado')
        self.aprobar();r=self.db.get(m.ReembolsoModel,1)
        self.assertEqual((r.estado_solicitud,r.revisado_por_id),('aprobado',125))
        self.assertIsNotNone(r.reembolsado_en);self.assertIsNotNone(r.revisado_en)
        self.assertEqual(self.db.query(m.NotificacionModel).count(),1)
        self.assertIn('efectivo',self.db.query(m.NotificacionModel).one().contexto['texto'])
        self.assertEqual(self.db.get(m.ProductoModel,1).stock_fisico,100)
        self.senal.assert_called_once()

    def test_reintento_no_repite_efectivo_correo_ni_revision(self):
        self.aprobar();fecha=self.db.get(m.ReembolsoModel,1).reembolsado_en
        self.aprobar()
        self.assertEqual(self.db.get(m.ReembolsoModel,1).reembolsado_en,fecha)
        self.assertEqual(self.db.query(m.NotificacionModel).count(),1);self.senal.assert_called_once()

    def test_denegacion_guarda_motivo_y_no_devuelve_dinero(self):
        self.uc.decidir(self.staff,1,'denegado','  El artículo fue dañado por mal uso.  ')
        r=self.db.get(m.ReembolsoModel,1)
        self.assertEqual(r.observacion_revision,'El artículo fue dañado por mal uso.');self.assertIsNone(r.reembolsado_en)
        self.assertIn(r.observacion_revision,self.db.query(m.NotificacionModel).one().contexto['texto'])
        self.uc.decidir(self.staff,1,'denegado',r.observacion_revision)
        self.assertEqual(self.db.query(m.NotificacionModel).count(),1)
        with self.assertRaises(ValueError):self.uc.decidir(self.staff,1,'denegado','Otro motivo de rechazo distinto')

    def test_motivo_obligatorio_y_decision_final_no_se_revierte(self):
        with self.assertRaises(ValueError):self.uc.decidir(self.staff,1,'denegado',' ')
        with self.assertRaises(ValueError):self.uc.decidir(self.staff,1,'cancelado')
        self.aprobar()
        with self.assertRaises(ValueError):self.uc.decidir(self.staff,1,'denegado','Otro motivo de rechazo distinto')
        with self.assertRaises(ValueError):GestionarReembolsoCliente(PostgresReembolsoClienteRepository(self.db)).cancelar(self.actor,1)

    def test_no_decide_solicitud_cancelada(self):
        self.db.get(m.ReembolsoModel,1).estado_solicitud='cancelado';self.db.commit()
        with self.assertRaises(ValueError):self.aprobar()
        self.assertEqual(self.db.query(m.NotificacionModel).count(),0)

    def test_cliente_no_decide_ni_configura_y_el_rol_se_revalida(self):
        with self.assertRaises(PermissionError):self.uc.decidir(self.actor,1,'aprobado',efectivo_entregado=True)
        with self.assertRaises(PermissionError):self.uc.agregar_categoria(self.actor,1)
        with self.assertRaises(PermissionError):self.uc.eliminar_categoria(self.actor,1)
        with self.assertRaises(PermissionError):self.uc.decidir(SimpleNamespace(registro=123,rol='trabajador'),1,'aprobado',efectivo_entregado=True)

    def test_linea_no_registra_reembolso_ni_se_convierte_a_efectivo(self):
        self.db.get(m.ReembolsoModel,1).metodo_devolucion='en_linea'
        self.db.get(m.OrdenPedidoModel,1).metodo_pago='virtual';self.db.commit()
        with self.assertRaises(ValueError):self.aprobar()
        self.uc.decidir(self.staff,1,'aprobado')
        self.assertIsNone(self.db.get(m.ReembolsoModel,1).reembolsado_en)
        self.assertIn('todavía no se ha devuelto dinero',self.db.query(m.NotificacionModel).one().contexto['texto'])
        self.assertIsNone(self.db.get(m.ReembolsoModel,1).mercadopago_refund_id)

    def test_rollback_conserva_pendiente_sin_correo(self):
        self.senal.side_effect=RuntimeError('Señal de prueba')
        with self.assertRaises(RuntimeError):self.aprobar()
        self.assertEqual(self.db.get(m.ReembolsoModel,1).estado_solicitud,'pendiente')
        self.assertEqual(self.db.query(m.NotificacionModel).count(),0)

    def test_configuracion_idempotente_y_sin_cambiar_solicitudes_anteriores(self):
        uno=self.uc.agregar_categoria(self.staff,1);dos=self.uc.agregar_categoria(self.staff,1)
        self.assertEqual(uno,dos);self.assertEqual(self.db.query(m.CategoriaSinGarantiaModel).count(),1)
        self.uc.eliminar_categoria(self.staff,uno['id']);self.uc.eliminar_categoria(self.staff,uno['id'])
        self.assertEqual(self.db.query(m.CategoriaSinGarantiaModel).count(),0)
        self.assertEqual(self.db.get(m.ReembolsoModel,1).estado_solicitud,'pendiente')

    def test_no_admite_categoria_inexistente_o_inactiva(self):
        with self.assertRaises(ValueError):self.uc.agregar_categoria(self.staff,999)
        self.db.get(m.CategoriaModel,1).activa=False;self.db.commit()
        with self.assertRaises(ValueError):self.uc.agregar_categoria(self.staff,1)

    def test_cursor_individual_monotono_no_consume_eventos_futuros_ni_pedidos(self):
        self.db.add(m.AvisoReembolsoModel(reembolso_id=1));self.db.commit()
        avisos=PostgresAvisosReembolsoRepository(self.db)
        self.assertTrue(avisos.estado(125)['hay_nuevos']);self.assertFalse(avisos.reconocer(125,999)['hay_nuevos'])
        self.assertTrue(avisos.estado(123)['hay_nuevos']);avisos.reconocer(125,0)
        self.assertEqual(self.db.get(m.LecturaAvisosReembolsoModel,125).ultimo_evento,1)
        self.assertEqual(self.db.query(m.LecturaAvisosPedidoModel).count(),0)
        self.db.add(m.ReembolsoModel(id=2,pedido_id=1,importe=1,motivo='Otra solicitud',estado_solicitud='pendiente',clave_idempotencia=uuid4()))
        self.db.flush();self.db.add(m.AvisoReembolsoModel(reembolso_id=2));self.db.commit()
        self.assertTrue(avisos.reconocer(125,1)['hay_nuevos'])

    def test_creacion_publica_aviso_durable_una_sola_vez(self):
        self.db.get(m.ReembolsoModel,1).estado_solicitud='cancelado';self.db.commit()
        ejecutar=self.db.execute
        def sin_advisory(sentencia,*args,**kwargs):
            return None if 'pg_advisory_xact_lock' in str(sentencia) else ejecutar(sentencia,*args,**kwargs)
        with patch.object(self.db,'execute',side_effect=sin_advisory),patch('app.adapters.outbound.eventos.reembolsos.notificar_pedidos') as notificar:
            uc=GestionarReembolsoCliente(PostgresReembolsoClienteRepository(self.db));clave=uuid4()
            uno=uc.solicitar(self.actor,1,1,'El producto no funciona bien',clave)
            dos=uc.solicitar(self.actor,1,1,'El producto no funciona bien',clave)
            self.assertEqual(uno['id'],dos['id']);self.assertEqual(self.db.query(m.AvisoReembolsoModel).count(),1)
            notificar.assert_called_once();self.assertEqual(notificar.call_args.kwargs['recurso'],'reembolsos')

    def test_reintento_correo_fallido_no_repite_decision(self):
        self.aprobar()
        class Correo:
            def __init__(self):self.claves=[];self.fallar=True
            def enviar_reembolso(self,destinatario,asunto,texto,clave):
                self.claves.append(clave)
                if self.fallar:raise ConnectionError('Proveedor de prueba')
        correo=Correo();fabrica=lambda:Session(self.engine)
        procesar_correos_reembolsos(fabrica,correo);self.db.expire_all()
        n=self.db.query(m.NotificacionModel).one();self.assertEqual((n.estado,n.intentos),('fallido',1))
        correo.fallar=False;procesar_correos_reembolsos(fabrica,correo);procesar_correos_reembolsos(fabrica,correo);self.db.expire_all()
        n=self.db.query(m.NotificacionModel).one();self.assertEqual((n.estado,n.intentos),('enviado',2))
        self.assertEqual(correo.claves,['reembolso-decision:1','reembolso-decision:1'])

    def test_no_mas_de_cinco_intentos_de_correo(self):
        self.aprobar()
        class Correo:
            def enviar_reembolso(self,*args):raise ConnectionError('Proveedor de prueba')
        for _ in range(7):procesar_correos_reembolsos(lambda:Session(self.engine),Correo())
        self.db.expire_all();self.assertEqual(self.db.query(m.NotificacionModel).one().intentos,5)

    def test_formulario_no_admite_importe_revisor_o_booleano_ambiguo(self):
        for extra in [{'importe':1},{'revisado_por_id':999},{'efectivo_entregado':'true'}]:
            with self.assertRaises(ValidationError):DecisionRequest(decision='aprobado',**extra)

# El transporte autentica la sesión de nuevo y no mezcla el recurso de los sockets.
class TransporteReembolsoTests(unittest.IsolatedAsyncioTestCase):
    async def test_cada_socket_ignora_las_senales_del_otro_modulo(self):
        import asyncio
        import os
        from fastapi import WebSocketDisconnect
        from app.adapters.inbound.api.routes.pedido.flujo_pedido_router import transmitir
        for cliente, reembolsos in [(False,True),(False,False),(True,False)]:
            cola=asyncio.Queue()
            relevante={'tipo':'nuevo','registro':123}
            irrelevante={'tipo':'nuevo','registro':123}
            (relevante if reembolsos else irrelevante)['recurso']='reembolsos'
            cola.put_nowait(irrelevante);cola.put_nowait(relevante)
            class Escucha:
                def suscribir(self):return cola
                def retirar(self,c):self.retirada=c
            escucha=Escucha()
            class Socket:
                headers={'origin':'http://localhost:5173'};cookies={'sesion':'qa'}
                app=SimpleNamespace(state=SimpleNamespace(avisos_pedidos=escucha))
                def __init__(self):self.mensajes=[]
                async def accept(self):pass
                async def send_json(self,dato):
                    self.mensajes.append(dato)
                    if len(self.mensajes)==2:raise WebSocketDisconnect()
                async def close(self,code):pass
            ws=Socket()
            with patch.dict(os.environ,{'CORS_ORIGINS':'http://localhost:5173'}),patch('app.adapters.inbound.api.routes.pedido.flujo_pedido_router.estado_socket',return_value={'hay_nuevos':False,'hasta_evento':0,'registro':123}) as estado:
                await asyncio.wait_for(transmitir(ws,cliente=cliente,reembolsos=reembolsos), timeout=5)
                self.assertEqual(estado.call_count,3)
                self.assertEqual(estado.call_args.args,('qa',cliente,reembolsos))
                self.assertEqual(len(ws.mensajes),2)
                self.assertIs(escucha.retirada,cola)
