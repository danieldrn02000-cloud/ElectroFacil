from app.adapters.outbound.pagos.diagnostico import discrepancia
from app.adapters.outbound.pagos.cancelacion_checkout import CancelacionCheckout
from app.adapters.outbound.pagos.pago_pedido_existente import PagoPedidoExistente
from app.adapters.outbound.pagos.diagnostico import fallo
from app.domain.ports.pago.checkout_repository import CheckoutRepository
from app.domain.policies.pago_checkout import validar_pago, DiscrepanciaPago
import os
from uuid import uuid4
from decimal import Decimal
from types import SimpleNamespace
from datetime import datetime, timezone
from app.infrastructure.database import models as m
from app.domain.policies.carrito_y_mostrador import validar_existencias
from app.domain.policies.pedido_programado import validar_fecha
from app.domain.policies.disponibilidad_producto import estado_disponibilidad
from app.adapters.outbound.repositories.catalogo.postgres_carrito_actual_repository import PostgresCarritoActualRepository
from app.adapters.outbound.repositories.pedido.postgres_franja_recoleccion_repository import PostgresRepository as Franjas
from app.application.use_cases.pedido.franja_recoleccion_UC.ReservarFranja import ReservarFranja
from app.adapters.outbound.repositories.pedido.postgres_flujo_pedido_repository import PostgresFlujoPedidoRepository
from app.adapters.outbound.seguridad.credenciales_recoleccion import CredencialesRecoleccionSeguras
from app.adapters.outbound.eventos.postgres_notificaciones import registrar_aviso_pedido
from app.adapters.outbound.pagos.mercado_pago import MercadoPago
from app.adapters.outbound.pagos.historial_checkout import registrar_inicio, registrar_pago
from app.adapters.outbound.eventos.correos_pagos import encolar_pago_aprobado

# Pedido y pago se confirman en una transacción; la reserva existe antes del pedido comercial.
class PostgresCheckout(PagoPedidoExistente,CancelacionCheckout,CheckoutRepository):
    #recibe sesión de sqlAlchemy, proveedor de pagos opcional y el repositorio que recupera y bloque usuarios, carritos y productos
    def __init__(self, db, proveedor=None): self.db=db; self.mp=proveedor or MercadoPago(); self.carritos=PostgresCarritoActualRepository(db)

    #preparar la compra, recibe actor y solicitud: contienen el carrito, su revisión y la fecha programada
    def iniciar(self, actor, solicitud):
        #se verifica que el rol sea cliente
        if actor.rol != 'cliente': raise PermissionError('Se requiere una cuenta de cliente.')
        
        #se verifican las variables, que las urls utilizen https, que 
        if isinstance(self.mp, MercadoPago):
            for variable in ['MP_ACCESS_TOKEN','MP_COLLECTOR_ID','MP_WEBHOOK_SECRET','REGISTRATION_CODE_SECRET']:
                if not os.getenv(variable): raise fallo('CHECKOUT_CONFIG_MISSING','preparar_checkout','El pago en línea no está disponible por ahora.',detalle=f'Falta {variable}.')
            if not os.getenv('MP_FRONTEND_URL','').startswith('https://') or not os.getenv('MP_WEBHOOK_URL','').startswith('https://'):
                raise fallo('CHECKOUT_CONFIG_URLS','preparar_checkout','El pago en línea no está disponible por ahora.',detalle='MP_FRONTEND_URL o MP_WEBHOOK_URL no usan HTTPS.')

        #se obtiene usuario y su carrito activos   
        usuario=self.carritos._usuario(actor)
        #with_for_update sirve para bloquear filas y evitar conflictos de concurerencia, y one or none se utiliza para garantizar que el resultado contenga como max un registro.
        carrito=self.db.query(m.CarritoModel).filter_by(id=solicitud.carrito_id,registro_usuario=actor.registro,estado=True).with_for_update().one_or_none()
        if not carrito: raise LookupError('Carrito no encontrado.') 

        #se busca si el carrito tienn un intento de checkout    
        intento=self.db.query(m.IntentoCheckoutModel).filter_by(carrito_id=carrito.id).filter(m.IntentoCheckoutModel.estado!='cancelado').one_or_none()
        #si existe el intento, lo reutiliza, si no prepara uno nuevo
        if not intento:
            #recupera los articulos y bloquea los productos
            items=self.carritos._items(carrito);productos=self.carritos._productos([i.producto_id for i in items],bloquear=True)
            vista=self.carritos._publico(carrito,items,productos)
            #detecta si el resumen que confirmo el cliente ya cambió.
            if not items or vista['revision'] != solicitud.revision: raise ValueError('El carrito cambió. Revisa el resumen.')
            cotizacion = vista['pago_en_linea']
            if cotizacion['total'] is None:
                raise ValueError(f"El subtotal mínimo para pagar en línea es ${cotizacion['minimo']} MXN.")
            total = Decimal(cotizacion['total'])
            if total != solicitud.total:
                raise ValueError('El total del pago en línea cambió. Recarga el carrito y revisa el resumen.')
            
            #se comprueba que el carrito tenga articulos
            filas=[]
            for i in items:
                p,activa=productos[i.producto_id]
                #simple namespace agrupa los atributos que necesita la politica validar existencias, sin construir otra entidad completa
                validar_existencias(SimpleNamespace(activo=p.activo, categoria_activa=activa, stock_fisico=p.stock_fisico,
                                                    stock_reservado=p.stock_reservado,nombre=p.nombre), i.cantidad)
                if estado_disponibilidad(p.stock_disponible,p.stock_referencia) != 'disponible': raise ValueError('Hay productos escasos o agotados.')
                #por cada producto guarda una copia, esa copia será la base de los detalles del pedido.
                filas.append({'producto_id':p.id,'nombre':p.nombre,'precio':str(p.precio),'cantidad':i.cantidad})
            
            #validacion de fecha
            fecha=validar_fecha(solicitud.fecha_programada)
            #confirmar=false permite que la reserva forme parte de la transacción actual, sin conrfirmar por separado
            franja=ReservarFranja(Franjas(self.db,confirmar=False)).ejecutar(fecha) 
            #crea un intento de checkout y se agrega a la bd
            intento=m.IntentoCheckoutModel(id=str(uuid4()),registro=actor.registro,carrito_id=carrito.id,
                franja_id=franja.id,fecha_programada=fecha,total=total,items=filas,estado='pendiente')
            self.db.add(intento)
            self.db.flush()
            registrar_inicio(self.db,intento)

            #reserva las unidades
            for i in filas:
                p,_=productos[i['producto_id']];p.stock_reservado+=i['cantidad'];p.stock_disponible=p.stock_fisico-p.stock_reservado
                self.db.add(m.MovimientoInventarioModel(producto_id=p.id,tipo='reserva_checkout',delta_fisico=0,
                delta_reservado=i['cantidad'],motivo='Reserva para pago en línea.',responsable_registro=actor.registro,
                clave_operacion=f'checkout:{intento.id}:{p.id}'))
            self.db.commit()

        elif intento.total != solicitud.total:
            raise ValueError('Ya tienes un pago en curso con otro importe. Recarga el carrito para consultarlo.')
 
        if intento.estado in {'cancelando','revision'}: return self.publico(intento)
        if not intento.checkout_url:
            # Clave estable: una respuesta perdida no crea un intento local diferente.
            resultado=self.mp.crear(intento,usuario.correo)
            intento.preference_id=resultado['id'];intento.checkout_url=resultado['init_point']
            self.db.commit()
        return self.publico(intento)

    #limita la respuesta al front
    def publico(self,i):
        return {'id':i.id,'estado':i.estado,'checkout_url':i.checkout_url,'preference_id':i.preference_id,'pedido_id':i.pedido_id,
                'pedido_objetivo_id':i.pedido_objetivo_id}

    #recuperar el resultado, es llamado por la pantalla de espera
    def consultar(self, actor, id, revisar=False):
        i=self.db.get(m.IntentoCheckoutModel,id)
        if not i or i.registro != actor.registro or actor.rol != 'cliente': raise LookupError('Intento no encontrado.')
        if i.pedido_id or i.estado=='cancelado': return self.publico(i)
        if i.estado=='revision':
            if not revisar or i.reservas_liberadas_en: return self.publico(i)
            self.carritos._usuario(actor)
            i=self.db.query(m.IntentoCheckoutModel).filter_by(id=id).populate_existing().with_for_update().one()
            if i.estado!='revision' or i.reservas_liberadas_en: return self.publico(i)
            # Solo una consulta explícita puede retomar un intento pausado tras corregir la causa.
            i.estado='cancelando' if i.cancelacion_solicitada_en else 'pendiente'
            i.proxima_revision_en=datetime.now(timezone.utc) if i.estado=='cancelando' else None
            i.intentos_conciliacion=0;self.db.commit()
        if i.estado=='cancelando': return self.reconciliar_cancelacion(i.id)
        #si falta el enlace de checkout, intenta crear y guardar la preferencia
        #esto permite recuperar el cadso donde se guardó el intento local, pero falló la creación remota
        if not i.checkout_url:
            usuario=self.db.get(m.UsuarioModel,i.registro)
            respuesta=self.mp.crear(i,usuario.correo)
            i.preference_id=respuesta['id'];i.checkout_url=respuesta['init_point'];self.db.commit()

        # La búsqueda paginada conserva todos los resultados, incluidos los rechazos anteriores.
        pagos=self.mp.pagos_cancelacion(i.id)
        self._confirmar_pagos(pagos)
        #expire all sirve para que las lecutras siguientes recuperen el estado actualizado desde posgres
        self.db.expire_all() 
        return self.publico(self.db.get(m.IntentoCheckoutModel,id))

    #validar y crear el pedido
    def confirmar(self,pago):
        #encuentra el intento utilizando la referencia externa
        referencia=pago.get('external_reference')
        i=self.db.get(m.IntentoCheckoutModel,referencia) if referencia else None
        if not i: #si el pago no corresponde a un intento conocido, termina sin hacer nada
            return  

        #se bloquean el usuario y el intento, este orden coorina la confirmación con otras operaciones del carrito
        self.db.query(m.UsuarioModel).filter_by(registro=i.registro).with_for_update().one()
        i=self.db.query(m.IntentoCheckoutModel).filter_by(id=i.id).populate_existing().with_for_update().one()
        try:
            validar_pago(pago,i.id,i.total,os.getenv('MP_COLLECTOR_ID'),os.getenv('MP_TEST_MODE','true').lower()=='true')
        except DiscrepanciaPago as error:
            raise discrepancia(error) from None

        registrar_pago(self.db,i,pago)
        if pago.get('status')=='approved':
            encolar_pago_aprobado(self.db,i,pago)
        if i.pedido_id:
            self.db.commit();return

        #se obtiene el estado del pago
        estado=pago.get('status')
        #si el pago todavia no está aprobado
        if estado!='approved': 
            if i.estado in {'cancelando','cancelado','revision'}: self.db.commit();return

            #rejected y canceled a menor que corresponda al rechazo ignorado de un reintento, se consideran como fallo
            #rechazo ignrado permite que, al reintentar, el rechazo viejo no mande inmediatamente al cliente otra vez a fallo pago
            if estado in {'rejected','cancelled'} and str(pago['id'])!=i.rechazo_ignorado: i.estado='fallido'
            elif estado not in {'rejected','cancelled'}: i.estado='pendiente' #los demas como pendiente
            self.db.commit();return

        #verificacion de reservas libreadas
        if i.reservas_liberadas_en:
            i.estado='revision';i.proxima_revision_en=None;i.payment_id=str(pago['id']);self.db.commit()
            fallo('MP_LATE_APPROVAL','confirmar_pago','Un pago recibido después de cancelar requiere revisión del personal.')
            return

        if i.pedido_objetivo_id:
            self._confirmar_pedido_existente(i, pago)
            return

        #cuando el pedido está aprobado bloquea los productos y el carrito
        productos=self.carritos._productos([x['producto_id'] for x in i.items],bloquear=True)
        carrito=self.db.query(m.CarritoModel).filter_by(id=i.carrito_id).with_for_update().one()
        if not carrito.estado: raise ValueError('El carrito pagado requiere revisión del personal.')

        pedido=m.OrdenPedidoModel(registro_usuario=i.registro,carrito_id=i.carrito_id,franja_id=i.franja_id,
            fecha_programada=i.fecha_programada, metodo_pago='virtual',total=i.total,estado_pedido='pendiente',
            estado_pago='finalizado',clave_idempotencia=f'checkout:{i.id}')
        self.db.add(pedido);self.db.flush()
        
        
        repo=PostgresFlujoPedidoRepository(self.db,CredencialesRecoleccionSeguras(os.environ['REGISTRATION_CODE_SECRET']))
        repo._asegurar_credenciales(pedido)
        for x in i.items:
            p,_=productos[x['producto_id']]
            if p.stock_reservado<x['cantidad']: raise ValueError('Reserva pagada inconsistente.')
            self.db.add(m.DetallePedidoModel(orden_pedido_id=pedido.id,producto_id=p.id,cantidad=x['cantidad'],precio_unitario=Decimal(x['precio']),nombre_producto=x['nombre'],activo=True,listo=False))

        for item in self.carritos._items(carrito): item.activo=False
        carrito.estado=False;i.pedido_id=pedido.id;i.payment_id=str(pago['id']);i.estado='aprobado';i.proxima_revision_en=None
        self._registrar_pago(pedido,i,pago)
        repo._historial(pedido,SimpleNamespace(registro=i.registro),'creado')
        registrar_aviso_pedido(self.db,pedido,'nuevo');self.db.commit()

    def _registrar_pago(self,pedido,i,pago):
        registrar_pago(self.db,i,pago,pedido)

    def _confirmar_pagos(self,pagos):
        # Guardar todos los intentos; los aprobados se aplican al final para no perder rechazos previos.
        for pago in sorted(reversed(pagos),key=lambda p:p.get('status')=='approved'):
            self.confirmar(pago)
