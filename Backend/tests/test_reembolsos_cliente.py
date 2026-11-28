import unittest
from unittest.mock import patch
from datetime import datetime,timezone
from uuid import uuid4
from decimal import Decimal
from types import SimpleNamespace
import test_cancelacion_checkout as fixture
from app.infrastructure.database import models as m
from app.adapters.outbound.repositories.pago.postgres_reembolso_cliente_repository import PostgresReembolsoClienteRepository
from app.application.use_cases.pago.GestionarReembolsoCliente import GestionarReembolsoCliente
from app.adapters.outbound.consultas.postgres_lecturas_repository import PostgresLecturasRepository
from app.adapters.inbound.api.routes.pago.reembolso_cliente_router import SolicitudRequest
from pydantic import ValidationError

# Transacciones SQLite aisladas sin proveedor financiero; no simulan bloqueos de PostgreSQL.
class ReembolsoClienteTests(unittest.TestCase):
    def setUp(self):
        # PostgreSQL entrega la señal transaccional; SQLite verifica las reglas sin pg_notify.
        for ruta in ['registrar_aviso_reembolso', 'notificar_reembolsos']:
            parche = patch('app.adapters.outbound.repositories.pago.postgres_reembolso_cliente_repository.' + ruta)
            parche.start()
            self.addCleanup(parche.stop)
        fixture.CancelacionTests.setUp(self)
        self.db.add(m.OrdenPedidoModel(id=1,registro_usuario=123,metodo_pago='pago fisico con tarjeta',total=24,estado_pedido='mostrador',estado_pago='finalizado',entregado_en=datetime.now(timezone.utc),clave_idempotencia='venta-qa'))
        self.db.flush();self.db.add(m.DetallePedidoModel(id=1,orden_pedido_id=1,producto_id=1,cantidad=2,precio_unitario=12,nombre_producto='Producto histórico QA',activo=True,listo=True));self.db.commit()
        self.uc=GestionarReembolsoCliente(PostgresReembolsoClienteRepository(self.db));self.clave=uuid4()
    def tearDown(self):fixture.CancelacionTests.tearDown(self)
    def solicitar(self):return self.uc.solicitar(self.actor,1,1,'El producto no funciona correctamente.',self.clave)
    def test_fisico_sin_pago_virtual_calcula_importe_y_no_mueve_stock(self):
        resultado=self.solicitar();r=self.db.get(m.ReembolsoModel,resultado['id'])
        self.assertEqual(r.estado_solicitud,'pendiente');self.assertEqual(r.importe,Decimal('24'))
        self.assertIsNone(r.pago_id);self.assertEqual(r.metodo_devolucion,'efectivo')
        self.assertEqual(self.db.query(m.PagoVirtualModel).count(),0)
        self.assertEqual(self.db.get(m.ProductoModel,1).stock_fisico,100)
    def test_virtual_conserva_pago_sin_solicitar_devolucion_a_mp(self):
        p=self.db.get(m.OrdenPedidoModel,1);p.metodo_pago='virtual';p.estado_pedido='finalizado';p.franja_id=1
        self.db.add(m.PagoVirtualModel(pedido_id=1,importe=24,external_reference='qa',status='approved',mercadopago_payment_id='777'));self.db.commit()
        r=self.db.get(m.ReembolsoModel,self.solicitar()['id'])
        self.assertEqual(r.metodo_devolucion,'efectivo');self.assertEqual(r.pago_id,1)
        self.assertEqual(self.db.get(m.PagoVirtualModel,1).importe_reembolsado,0)
    def test_idempotencia_y_duplicado_activo(self):
        uno=self.solicitar();self.assertEqual(self.solicitar()['id'],uno['id'])
        self.clave=uuid4()
        with self.assertRaises(ValueError):self.solicitar()
        self.assertEqual(self.db.query(m.ReembolsoModel).count(),1)
    def test_cancelar_pendiente_idempotente_y_solicitar_nuevamente(self):
        r=self.solicitar();self.uc.cancelar(self.actor,r['id']);self.uc.cancelar(self.actor,r['id'])
        self.assertEqual(self.db.get(m.ReembolsoModel,r['id']).estado_solicitud,'cancelado')
        self.clave=uuid4();self.assertNotEqual(self.solicitar()['id'],r['id'])
    def test_rechaza_pedido_no_entregado(self):
        p=self.db.get(m.OrdenPedidoModel,1);p.estado_pedido='pendiente';p.entregado_en=None;self.db.commit()
        with self.assertRaises(ValueError):self.solicitar()
    def test_categoria_sin_garantia_se_filtra_y_se_verifica_en_backend(self):
        self.db.add(m.CategoriaSinGarantiaModel(nombre='Sin garantía QA',categoria_id=1));self.db.commit()
        detalles=PostgresLecturasRepository(self.db).listar('detalles',123,'cliente',100,0)
        self.assertTrue(detalles[0]['sin_garantia'])
        with self.assertRaises(ValueError):self.solicitar()
    def test_propiedad_en_creacion_cancelacion_y_lectura(self):
        otro=SimpleNamespace(registro=124,rol='cliente')
        with self.assertRaises(LookupError):self.uc.solicitar(otro,1,1,'Motivo de prueba suficiente',uuid4())
        r=self.solicitar()
        with self.assertRaises(LookupError):self.uc.cancelar(otro,r['id'])
        self.assertEqual(PostgresLecturasRepository(self.db).listar('reembolsos',124,'cliente',100,0),[])
        self.assertEqual(len(PostgresLecturasRepository(self.db).listar('reembolsos',123,'cliente',100,0)),1)
    def test_no_cancela_aprobado(self):
        r=self.solicitar();self.db.get(m.ReembolsoModel,r['id']).estado_solicitud='aprobado';self.db.commit()
        with self.assertRaises(ValueError):self.uc.cancelar(self.actor,r['id'])

    def test_lectura_incluye_nombre_del_personal_que_reviso(self):
        self.db.add(m.UsuarioModel(registro=456, nombre='Ana', apellidos='Pérez López',
            correo='personal@example.test', password_hash='qa', rol='trabajador', estado='activo'))
        self.db.commit()
        solicitud = self.db.get(m.ReembolsoModel, self.solicitar()['id'])
        lecturas = PostgresLecturasRepository(self.db)
        self.assertIsNone(lecturas.listar('reembolsos', 123, 'cliente', 100, 0)[0]['revisado_por_nombre'])
        solicitud.estado_solicitud = 'aprobado'
        solicitud.revisado_por_id = 456
        self.db.commit()

        for registro, rol in [(123, 'cliente'), (456, 'trabajador')]:
            with self.subTest(rol=rol):
                resultado = lecturas.listar('reembolsos', registro, rol, 100, 0)
                self.assertEqual(resultado[0]['revisado_por_nombre'], 'Ana Pérez López')

    def test_motivo_y_campos_de_formulario(self):
        with self.assertRaises(ValueError):self.uc.solicitar(self.actor,1,1,'  ',uuid4())
        with self.assertRaises(ValidationError):SolicitudRequest(pedido_id=1,detalle_id=1,motivo='Motivo suficiente',clave_idempotencia=str(uuid4()),importe=1,estado='aprobado')
    def test_personal_no_puede_solicitar_por_cliente(self):
        with self.assertRaises(PermissionError):self.uc.solicitar(SimpleNamespace(registro=123,rol='trabajador'),1,1,'Motivo suficiente',uuid4())

    def test_no_acepta_linea_de_otro_pedido(self):
        self.db.add(m.OrdenPedidoModel(id=2,registro_usuario=124,metodo_pago='fisico',total=12,estado_pedido='finalizado',estado_pago='finalizado',entregado_en=datetime.now(timezone.utc),clave_idempotencia='otro-qa'))
        self.db.flush();self.db.add(m.DetallePedidoModel(id=2,orden_pedido_id=2,producto_id=1,cantidad=1,precio_unitario=12,nombre_producto='Otra línea',activo=True,listo=True));self.db.commit()
        with self.assertRaises(LookupError):self.uc.solicitar(self.actor,1,2,'Motivo de prueba suficiente',uuid4())

    def test_misma_clave_con_otro_motivo_no_crea_otra_solicitud(self):
        self.solicitar()
        with self.assertRaises(ValueError):self.uc.solicitar(self.actor,1,1,'Otro motivo diferente suficiente',self.clave)
        self.assertEqual(self.db.query(m.ReembolsoModel).count(),1)

    def test_pedido_sin_pago_y_saldo_comprometido_no_admiten_solicitud(self):
        p=self.db.get(m.OrdenPedidoModel,1);p.estado_pago='pendiente';self.db.commit()
        with self.assertRaises(ValueError):self.solicitar()
        p.estado_pago='finalizado'
        self.db.add(m.ReembolsoModel(pedido_id=1,pago_id=None,importe=1,motivo='Solicitud histórica',estado_solicitud='aprobado',clave_idempotencia=uuid4()));self.db.commit()
        with self.assertRaises(ValueError):self.solicitar()

    def test_crud_antiguo_no_permite_escrituras_que_omitan_validacion(self):
        from fastapi import HTTPException
        from app.adapters.inbound.api.dependencias.reembolsos import solo_lectura_reembolsos_legacy
        for metodo in ['POST','PATCH','DELETE']:
            with self.assertRaises(HTTPException) as fallo:solo_lectura_reembolsos_legacy(SimpleNamespace(method=metodo))
            self.assertEqual(fallo.exception.status_code,409)
        self.assertIsNone(solo_lectura_reembolsos_legacy(SimpleNamespace(method='GET')))

    def preparar_vencido_pagado(self):
        from datetime import timedelta
        from app.domain.policies.elegibilidad_reembolso import MOTIVO_VENCIMIENTO
        p=self.db.get(m.OrdenPedidoModel,1)
        p.metodo_pago='virtual';p.estado_pedido='cancelado';p.estado_pago='reembolso pendiente'
        p.entregado_en=None;p.limite_prorroga=datetime.now(timezone.utc)-timedelta(hours=1)
        p.cancelado_en=datetime.now(timezone.utc);p.motivo_cancelacion=MOTIVO_VENCIMIENTO
        self.db.add(m.PagoVirtualModel(pedido_id=1,importe=24,external_reference='qa',status='approved',mercadopago_payment_id='777'))
        self.db.commit()
        return p

    def test_vencido_pagado_permite_reembolso_en_efectivo_aunque_no_tenga_garantia(self):
        self.preparar_vencido_pagado()
        self.db.add(m.CategoriaSinGarantiaModel(nombre='Sin garantía',categoria_id=1));self.db.commit()
        r=self.db.get(m.ReembolsoModel,self.solicitar()['id'])
        self.assertEqual(r.metodo_devolucion,'efectivo')
        self.assertEqual(r.importe,Decimal('24'))
        self.assertEqual(r.pago_id,1)
        self.assertEqual(self.db.get(m.ProductoModel,1).stock_fisico,100)
        with self.assertRaises(ValueError):
            self.uc.solicitar(self.actor,1,1,'Otra solicitud del mismo producto',uuid4())

    def test_no_habilita_cancelacion_voluntaria_ni_vencida_sin_pago(self):
        p=self.preparar_vencido_pagado()
        p.motivo_cancelacion='Cancelado por el cliente.';self.db.commit()
        with self.assertRaises(ValueError):self.solicitar()
        from app.domain.policies.elegibilidad_reembolso import MOTIVO_VENCIMIENTO
        p.motivo_cancelacion=MOTIVO_VENCIMIENTO;p.estado_pago='pendiente';self.db.commit()
        with self.assertRaises(ValueError):self.solicitar()
