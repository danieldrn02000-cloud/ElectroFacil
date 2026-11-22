import os
from datetime import datetime, timezone, timedelta
from app.infrastructure.database import models as m
from app.domain.policies.pago_checkout import validar_pago, DiscrepanciaPago
from app.adapters.outbound.pagos.diagnostico import fallo, discrepancia
from app.adapters.outbound.pagos.historial_checkout import registrar_pago
from app.adapters.outbound.pagos.agenda_checkout import registrar_fallo_cancelacion, utc

# Cancelación conservadora: cerrar la pasarela, conciliar pagos y recién entonces liberar.
class CancelacionCheckout:
    def cancelar(self, actor, id):
        self.carritos._usuario(actor)
        i=self.db.query(m.IntentoCheckoutModel).filter_by(id=id,registro=actor.registro).with_for_update().one_or_none()
        if not i or actor.rol!='cliente': raise LookupError('Intento no encontrado.')
        if i.pedido_id or i.estado in {'cancelado','revision'}: return self.publico(i)
        if i.estado != 'cancelando':
            i.estado='cancelando';i.proxima_revision_en=datetime.now(timezone.utc);i.intentos_conciliacion=0
            self.db.commit()
        return self.reconciliar_cancelacion(id)

    def reconciliar_cancelacion(self,id):
        try:
            return self._reconciliar_cancelacion(id)
        except Exception as error:
            # También programar fallos iniciados desde una petición HTTP, no solo del reloj.
            intento = self.db.info.pop('conciliacion_numero', None)
            registrar_fallo_cancelacion(self.db, id, error, intento)
            raise
        finally:
            self.db.info.pop('conciliacion_numero', None)

    def _reconciliar_cancelacion(self,id):
        i=self.db.get(m.IntentoCheckoutModel,id)
        if not i: raise LookupError('Intento no encontrado.')

        self.db.query(m.UsuarioModel).filter_by(registro=i.registro).with_for_update().one()
        i=self.db.query(m.IntentoCheckoutModel).filter_by(id=id).populate_existing().with_for_update().one()
        
        if i.pedido_id or i.estado!='cancelando':
            resultado=self.publico(i);self.db.rollback();return resultado
        ahora=datetime.now(timezone.utc)
        if i.proxima_revision_en and utc(i.proxima_revision_en)>ahora:
            resultado=self.publico(i);self.db.rollback();return resultado
        
        inicio=i.cancelacion_solicitada_en
        if inicio:
            if inicio.tzinfo is None: inicio=inicio.replace(tzinfo=timezone.utc)
            if ahora<inicio+timedelta(seconds=60):
                i.proxima_revision_en=inicio+timedelta(seconds=60)
                self.db.commit();return self.publico(i)
        i.intentos_conciliacion=(i.intentos_conciliacion or 0)+1
        self.db.info['conciliacion_numero']=i.intentos_conciliacion
        
        pagos=self.mp.pagos_cancelacion(i.id)
        for pago in pagos:
            self._validar_pago_cancelacion(pago,i)
        if any(pago.get('status')=='approved' for pago in pagos):
            self._confirmar_pagos(pagos)
            return self.publico(self.db.get(m.IntentoCheckoutModel,id))
        
        if not i.preference_id:
            raise fallo('MP_CANCEL_UNKNOWN_PREFERENCE','cancelar_checkout','No pudimos confirmar la cancelación. Conservamos tus reservas mientras se revisa el intento.')
        self.mp.expirar_preferencia(i.preference_id,i.id)
        
        if not inicio:
            # Dar margen a las operaciones que ya estuvieran viajando al proveedor.
            i.cancelacion_solicitada_en=datetime.now(timezone.utc)
            i.proxima_revision_en=i.cancelacion_solicitada_en+timedelta(seconds=60)
            self.db.commit()
            return self.publico(i)
        
        for pago in pagos:
            if pago.get('status') in {'pending','in_process','authorized'}:
                pago=self.mp.cancelar_pago(pago['id'],f'cancelar:{i.id}:{pago["id"]}')
                self._validar_pago_cancelacion(pago,i)
            if pago.get('status')=='approved':
                self.confirmar(pago);return self.publico(self.db.get(m.IntentoCheckoutModel,id))
            if pago.get('status') not in {'cancelled','rejected'}:
                raise fallo('MP_CANCEL_UNCERTAIN','cancelar_checkout','El pago aún no permite confirmar la cancelación. Tus reservas se conservan.')
        
        # Segunda lectura completa y consultas por ID; nunca liberar por un timeout o solo por la URL de retorno.
        for pago in self.mp.pagos_cancelacion(i.id):
            pago=self.mp.pago(pago['id'])
            self._validar_pago_cancelacion(pago,i)
            
            if pago.get('status')=='approved':
                self.confirmar(pago);return self.publico(self.db.get(m.IntentoCheckoutModel,id))
            if pago.get('status') not in {'cancelled','rejected'}:
                raise fallo('MP_CANCEL_UNCERTAIN','cancelar_checkout','La cancelación sigue pendiente de confirmación. Tus reservas se conservan.')
        return self._liberar_checkout(i,ahora)

    def _liberar_checkout(self,i,ahora):
        i.proxima_revision_en=None
        # Compartido con el abandono sin pagos; el llamador mantiene usuario e intento bloqueados.
        if i.pedido_objetivo_id:
            # Se cancela el intento, conservando el pedido físico y todas sus reservas.
            i.estado='cancelado'; i.reservas_liberadas_en=ahora; i.checkout_url=None
            self.db.commit(); return self.publico(i)
        cantidades={}
        
        for x in i.items: cantidades[x['producto_id']]=cantidades.get(x['producto_id'],0)+x['cantidad']
        productos=self.carritos._productos(list(cantidades),bloquear=True)
        
        if len(productos)!=len(cantidades): raise ValueError('La reserva requiere revisión del personal.')
        for id_producto,cantidad in cantidades.items():
            p,_=productos[id_producto]
            if p.stock_reservado<cantidad: raise ValueError('La reserva requiere revisión del personal.')
            
            p.stock_reservado-=cantidad;p.stock_disponible=p.stock_fisico-p.stock_reservado
            self.db.add(m.MovimientoInventarioModel(producto_id=p.id,tipo='liberacion_checkout',delta_fisico=0,delta_reservado=-cantidad,
                motivo='Cancelación de intento de pago confirmada.',responsable_registro=i.registro,clave_operacion=f'cancelar-checkout:{i.id}:{p.id}'))
        
        franja=self.db.query(m.FranjaRecoleccionModel).filter_by(id=i.franja_id).with_for_update().one()
        if franja.cupo<=0: raise ValueError('El cupo reservado requiere revisión del personal.')
        
        franja.cupo-=1;i.estado='cancelado';i.reservas_liberadas_en=ahora;i.checkout_url=None
        self.db.commit();return self.publico(i)

    def _validar_pago_cancelacion(self,pago,intento):
        try:
            validar_pago(pago,intento.id,intento.total,os.getenv('MP_COLLECTOR_ID'),os.getenv('MP_TEST_MODE','true').lower()=='true')
        except DiscrepanciaPago as error: raise discrepancia(error,'cancelar_checkout') from None
        registrar_pago(self.db,intento,pago)

    def abandonar(self,actor,id,permitir_rechazados=False):
        #obtienen usuario y obtienen su intento de checkout y verifica
        self.carritos._usuario(actor) 
        i=self.db.query(m.IntentoCheckoutModel).filter_by(id=id,registro=actor.registro).with_for_update().one_or_none()
        if not i or actor.rol!='cliente': raise LookupError('Intento no encontrado.')
        if i.pedido_id or i.estado in {'cancelado','cancelando','revision'}: return self.publico(i)

        #obtienen pagos y rechazados 
        pagos=self.mp.pagos_cancelacion(i.id)
        terminales = permitir_rechazados and all(p.get('status') in {'rejected','cancelled'} for p in pagos)
        if pagos and not terminales:
            self._confirmar_pagos(pagos)
            return self.publico(self.db.get(m.IntentoCheckoutModel,id))
        
        for pago in pagos: self._validar_pago_cancelacion(pago,i)
        if not i.preference_id:
            raise fallo('MP_CANCEL_UNKNOWN_PREFERENCE','abandonar_checkout','No pudimos comprobar el intento de pago. Tus reservas se conservan.')
        self.mp.expirar_preferencia(i.preference_id,i.id)
        
        # No basta con una búsqueda vacía antes de cerrar la pasarela: comprobar otra vez.
        pagos=self.mp.pagos_cancelacion(i.id)
        terminales = permitir_rechazados and all(p.get('status') in {'rejected','cancelled'} for p in pagos)
        
        if pagos and not terminales:
            self._confirmar_pagos(pagos)
            return self.publico(self.db.get(m.IntentoCheckoutModel,id))
        
        for pago in pagos: self._validar_pago_cancelacion(pago,i)
        i.cancelacion_solicitada_en=datetime.now(timezone.utc)
        return self._liberar_checkout(i,datetime.now(timezone.utc))
