from app.adapters.outbound.pagos.diagnostico import fallo
from app.domain.ports.pago.checkout_repository import CheckoutRepository
from app.domain.policies.pago_checkout import validar_pago
import os
from uuid import uuid4
from decimal import Decimal
from types import SimpleNamespace
from datetime import datetime, timezone
from app.infrastructure.database import models as m
from app.domain.policies.carrito_y_mostrador import total_carrito, validar_existencias
from app.domain.policies.pedido_programado import validar_fecha
from app.domain.policies.disponibilidad_producto import estado_disponibilidad
from app.adapters.outbound.repositories.catalogo.postgres_carrito_actual_repository import PostgresCarritoActualRepository
from app.adapters.outbound.repositories.pedido.postgres_franja_recoleccion_repository import PostgresRepository as Franjas
from app.application.use_cases.pedido.franja_recoleccion_UC.ReservarFranja import ReservarFranja
from app.adapters.outbound.repositories.pedido.postgres_flujo_pedido_repository import PostgresFlujoPedidoRepository
from app.adapters.outbound.seguridad.credenciales_recoleccion import CredencialesRecoleccionSeguras
from app.adapters.outbound.eventos.postgres_notificaciones import registrar_aviso_pedido
from app.adapters.outbound.pagos.mercado_pago import MercadoPago

# Pedido y pago se confirman en una transacción; la reserva existe antes del pedido comercial.
class PostgresCheckout(CheckoutRepository):
    def __init__(self, db, proveedor=None): self.db=db; self.mp=proveedor or MercadoPago(); self.carritos=PostgresCarritoActualRepository(db)

    def iniciar(self, actor, solicitud):
        if actor.rol != 'cliente': raise PermissionError('Se requiere una cuenta de cliente.')
        if isinstance(self.mp, MercadoPago):
            for variable in ['MP_ACCESS_TOKEN','MP_COLLECTOR_ID','MP_WEBHOOK_SECRET','REGISTRATION_CODE_SECRET']:
                if not os.getenv(variable): raise fallo('CHECKOUT_CONFIG_MISSING','preparar_checkout','El pago en línea no está disponible por ahora.',detalle=f'Falta {variable}.')
            if not os.getenv('MP_FRONTEND_URL','').startswith('https://') or not os.getenv('MP_WEBHOOK_URL','').startswith('https://'):
                raise fallo('CHECKOUT_CONFIG_URLS','preparar_checkout','El pago en línea no está disponible por ahora.',detalle='MP_FRONTEND_URL o MP_WEBHOOK_URL no usan HTTPS.')
        usuario=self.carritos._usuario(actor)
        carrito=self.db.query(m.CarritoModel).filter_by(id=solicitud.carrito_id,registro_usuario=actor.registro,estado=True).with_for_update().one_or_none()
        if not carrito: raise LookupError('Carrito no encontrado.')
        intento=self.db.query(m.IntentoCheckoutModel).filter_by(carrito_id=carrito.id).one_or_none()
        if not intento:
            items=self.carritos._items(carrito);productos=self.carritos._productos([i.producto_id for i in items],bloquear=True)
            vista=self.carritos._publico(carrito,items,productos)
            if not items or vista['revision'] != solicitud.revision: raise ValueError('El carrito cambió. Revisa el resumen.')
            filas=[]
            for i in items:
                p,activa=productos[i.producto_id]
                validar_existencias(SimpleNamespace(activo=p.activo,categoria_activa=activa,stock_fisico=p.stock_fisico,stock_reservado=p.stock_reservado,nombre=p.nombre),i.cantidad)
                if estado_disponibilidad(p.stock_disponible,p.stock_referencia) != 'disponible': raise ValueError('Hay productos escasos o agotados.')
                filas.append({'producto_id':p.id,'nombre':p.nombre,'precio':str(p.precio),'cantidad':i.cantidad})
            fecha=validar_fecha(solicitud.fecha_programada)
            franja=ReservarFranja(Franjas(self.db,confirmar=False)).ejecutar(fecha)
            intento=m.IntentoCheckoutModel(id=str(uuid4()),registro=actor.registro,carrito_id=carrito.id,franja_id=franja.id,fecha_programada=fecha,total=total_carrito(vista['items']),items=filas,estado='pendiente')
            self.db.add(intento)
            for i in filas:
                p,_=productos[i['producto_id']];p.stock_reservado+=i['cantidad'];p.stock_disponible=p.stock_fisico-p.stock_reservado
                self.db.add(m.MovimientoInventarioModel(producto_id=p.id,tipo='reserva_checkout',delta_fisico=0,delta_reservado=i['cantidad'],motivo='Reserva para pago en línea.',responsable_registro=actor.registro,clave_operacion=f'checkout:{intento.id}:{p.id}'))
            self.db.commit()
        if not intento.checkout_url:
            # Clave estable: una respuesta perdida no crea un intento local diferente.
            resultado=self.mp.crear(intento,usuario.correo)
            intento.preference_id=resultado['id'];intento.checkout_url=resultado['init_point']
            self.db.commit()
        return self.publico(intento)

    def publico(self,i):
        return {'id':i.id,'estado':i.estado,'checkout_url':i.checkout_url,'pedido_id':i.pedido_id}

    def consultar(self, actor, id):
        i=self.db.get(m.IntentoCheckoutModel,id)
        if not i or i.registro != actor.registro or actor.rol != 'cliente': raise LookupError('Intento no encontrado.')
        if i.pedido_id: return self.publico(i)
        if not i.checkout_url:
            usuario=self.db.get(m.UsuarioModel,i.registro)
            respuesta=self.mp.crear(i,usuario.correo)
            i.preference_id=respuesta['id'];i.checkout_url=respuesta['init_point'];self.db.commit()
        pagos=self.mp.pagos(i.id)
        aprobado=next((p for p in pagos if p.get('status')=='approved'),None)
        if aprobado or pagos: self.confirmar(aprobado or pagos[0])
        self.db.expire_all()
        return self.publico(self.db.get(m.IntentoCheckoutModel,id))

    def confirmar(self,pago):
        referencia=pago.get('external_reference')
        i=self.db.get(m.IntentoCheckoutModel,referencia) if referencia else None
        if not i: return
        # El usuario se bloquea primero, igual que al iniciar o modificar el carrito.
        self.db.query(m.UsuarioModel).filter_by(registro=i.registro).with_for_update().one()
        i=self.db.query(m.IntentoCheckoutModel).filter_by(id=i.id).populate_existing().with_for_update().one()
        if i.pedido_id: self.db.rollback();return
        try:
            validar_pago(pago,i.id,i.total,os.getenv('MP_COLLECTOR_ID'),os.getenv('MP_TEST_MODE','true').lower()=='true')
        except ValueError:
            raise fallo('MP_PAYMENT_MISMATCH','confirmar_pago','El pago necesita revisión antes de confirmar tu pedido.',
                detalle='Revisar ambiente, referencia, moneda, receptor e importe del pago; no se creó el pedido.') from None
        estado=pago.get('status')
        if estado!='approved':
            if estado in {'rejected','cancelled'} and str(pago['id'])!=i.rechazo_ignorado: i.estado='fallido'
            elif estado not in {'rejected','cancelled'}: i.estado='pendiente'
            self.db.commit();return
        productos=self.carritos._productos([x['producto_id'] for x in i.items],bloquear=True)
        carrito=self.db.query(m.CarritoModel).filter_by(id=i.carrito_id).with_for_update().one()
        if not carrito.estado: raise ValueError('El carrito pagado requiere revisión del personal.')
        pedido=m.OrdenPedidoModel(registro_usuario=i.registro,carrito_id=i.carrito_id,franja_id=i.franja_id,fecha_programada=i.fecha_programada,
            metodo_pago='virtual',total=i.total,estado_pedido='pendiente',estado_pago='finalizado',clave_idempotencia=f'checkout:{i.id}')
        self.db.add(pedido);self.db.flush()
        repo=PostgresFlujoPedidoRepository(self.db,CredencialesRecoleccionSeguras(os.environ['REGISTRATION_CODE_SECRET']))
        repo._asegurar_credenciales(pedido)
        for x in i.items:
            p,_=productos[x['producto_id']]
            if p.stock_reservado<x['cantidad']: raise ValueError('Reserva pagada inconsistente.')
            self.db.add(m.DetallePedidoModel(orden_pedido_id=pedido.id,producto_id=p.id,cantidad=x['cantidad'],precio_unitario=Decimal(x['precio']),nombre_producto=x['nombre'],activo=True,listo=False))
        for item in self.carritos._items(carrito): item.activo=False
        carrito.estado=False;i.pedido_id=pedido.id;i.payment_id=str(pago['id']);i.estado='aprobado'
        pv=m.PagoVirtualModel(pedido_id=pedido.id,importe=i.total,external_reference=i.id,mercadopago_payment_id=str(pago['id']),mercadopago_preference_id=i.preference_id,
            status='approved',status_detail=pago.get('status_detail'),moneda='MXN',aprobado_en=datetime.now(timezone.utc),metodo_pago_id=pago.get('payment_method_id'),tipo_pago_id=pago.get('payment_type_id'))
        self.db.add(pv);self.db.flush()
        self.db.add(m.EventoPagoModel(pago_id=pv.id,accion='pago_aprobado',status='approved',status_detail=pago.get('status_detail')))
        repo._historial(pedido,SimpleNamespace(registro=i.registro),'creado')
        registrar_aviso_pedido(self.db,pedido,'nuevo');self.db.commit()
