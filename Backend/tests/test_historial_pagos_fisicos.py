import unittest
from datetime import datetime, timedelta, timezone
from app.infrastructure.database import models as m
from app.adapters.outbound.consultas.postgres_lecturas_repository import PostgresLecturasRepository
from app.application.use_cases.consultas.ListarDatos import ListarDatos
import test_cancelacion_checkout as soporte


class HistorialPagosFisicosTests(unittest.TestCase):
    setUp=soporte.CancelacionTests.setUp
    tearDown=soporte.CancelacionTests.tearDown

    def agregar(self,id,registro=123,metodo='pago fisico con efectivo',estado_pago='finalizado',entregado=True,horas=0):
        fecha=datetime(2026,11,20,18,tzinfo=timezone.utc)+timedelta(hours=horas)
        self.db.add(m.OrdenPedidoModel(id=id,registro_usuario=registro,metodo_pago=metodo,total=24,
            estado_pedido='mostrador' if entregado else 'pendiente',estado_pago=estado_pago,
            creado_en=fecha-timedelta(days=2),entregado_en=fecha if entregado else None,
            clave_idempotencia=f'historial-fisico:{id}'))
        self.db.commit()
        return fecha

    def lectura(self,registro=123,rol='cliente',limite=100,desplazamiento=0):
        return ListarDatos(PostgresLecturasRepository(self.db)).ejecutar('pagos_fisicos',registro,rol,limite,desplazamiento)

    def test_muestra_efectivo_y_tarjeta_con_fecha_de_cobro_y_no_de_creacion(self):
        efectivo=self.agregar(1)
        tarjeta=self.agregar(2,metodo='pago fisico con tarjeta',horas=1)
        filas=self.lectura()
        self.assertEqual([p['pedido_id'] for p in filas],[2,1])
        self.assertEqual([p['metodo'] for p in filas],['tarjeta','efectivo'])
        self.assertEqual(filas[0]['aprobado_en'].replace(tzinfo=timezone.utc),tarjeta)
        self.assertEqual(filas[1]['creado_en'].replace(tzinfo=timezone.utc),efectivo)
        self.assertEqual(filas[0]['importe'],'24.00')
        self.assertNotIn('clave_idempotencia',filas[0])
        self.assertNotIn('registro_usuario',filas[0])

    def test_no_incluye_selecciones_pendientes_pagos_no_confirmados_ni_pagos_virtuales(self):
        self.agregar(1,metodo='fisico',entregado=False,estado_pago='pendiente')
        self.agregar(2,metodo='pago fisico con efectivo',entregado=False)
        self.agregar(3,metodo='pago fisico con tarjeta',estado_pago='rechazado')
        self.agregar(4,metodo='virtual')
        self.assertEqual(self.lectura(),[])

    def test_cliente_solo_ve_sus_pagos_y_personal_ve_todos(self):
        self.agregar(1);self.agregar(2,registro=124,horas=1)
        self.assertEqual([p['pedido_id'] for p in self.lectura()],[1])
        for rol in ['trabajador','administrador']:
            self.assertEqual([p['pedido_id'] for p in self.lectura(rol=rol)],[2,1])
        with self.assertRaises(PermissionError):self.lectura(rol='desconocido')

    def test_historial_conserva_cobro_original_despues_de_una_devolucion(self):
        self.agregar(1,estado_pago='reembolso')
        self.assertEqual(self.lectura()[0]['status'],'approved')

    def test_lectura_no_crea_pagos_virtuales_ni_eventos_y_pagina_despues_de_filtrar_propietario(self):
        self.agregar(1);self.agregar(2,registro=124,horas=1);self.agregar(3,horas=2)
        self.assertEqual(self.lectura(limite=1)[0]['pedido_id'],3)
        self.assertEqual(self.lectura(limite=1,desplazamiento=1)[0]['pedido_id'],1)
        self.assertEqual(self.db.query(m.PagoVirtualModel).count(),0)
        self.assertEqual(self.db.query(m.EventoPagoModel).count(),0)
