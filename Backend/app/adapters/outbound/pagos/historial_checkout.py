import hashlib
from datetime import datetime, timezone
from app.infrastructure.database import models as m

#añade nuevo registro de registro de inicio
def registrar_inicio(db, intento):
    db.add(m.EventoPagoModel(intento_checkout_id=intento.id, importe=intento.total,
        accion='checkout_iniciado', status='pendiente', clave_evento=f'checkout-iniciado:{intento.id}'))

#obtiene pago virtual, y si no hay crea uno y lo añade
def registrar_pago(db, intento, pago, pedido=None):
    """El llamador mantiene el usuario y el intento bloqueados; no confirmar aquí."""
    id_pago = str(pago['id'])
    pv = db.query(m.PagoVirtualModel).filter_by(mercadopago_payment_id=id_pago).one_or_none()
    if pv is None:
        pv = m.PagoVirtualModel(pedido_id=intento.pedido_id or intento.pedido_objetivo_id,
            importe=intento.total, external_reference=intento.id, mercadopago_payment_id=id_pago,
            mercadopago_preference_id=intento.preference_id, moneda='MXN')
        db.add(pv)
    elif pv.external_reference != intento.id:
        raise ValueError('El pago no corresponde al intento registrado.')
    
    #obtiene estado y detalle
    estado = pago.get('status')
    detalle = pago.get('status_detail')
    
    # Una notificación vieja pendiente/rechazada no degrada un cobro aprobado.
    if pv.status != 'approved' or estado not in {'pending','in_process','authorized','rejected','cancelled'}:
        pv.status=estado; pv.status_detail=detalle
    if pedido is not None:
        pv.pedido_id=pedido.id
    
    pv.metodo_pago_id=pago.get('payment_method_id'); pv.tipo_pago_id=pago.get('payment_type_id')
    if estado == 'approved' and pv.aprobado_en is None:
        pv.aprobado_en=datetime.now(timezone.utc)
    
    db.flush()
    firma=hashlib.sha256(f'{id_pago}:{estado}:{detalle}'.encode()).hexdigest()
    clave=f'mp-evento:{firma}'
    
    # Reutilizar también el evento aprobado creado por versiones anteriores.
    existente=db.query(m.EventoPagoModel).filter_by(pago_id=pv.id, status=estado, status_detail=detalle).first()
    if existente is None:
        acciones={'approved':'pago_aprobado', 'rejected':'pago_rechazado', 'cancelled':'pago_cancelado',
            'pending':'pago_pendiente', 'in_process':'pago_en_proceso', 'authorized':'pago_autorizado'}
    
        db.add(m.EventoPagoModel(pago_id=pv.id, intento_checkout_id=intento.id, importe=intento.total,
            accion=acciones.get(estado, f'pago_{estado}'), status=estado, status_detail=detalle, clave_evento=clave))
        db.flush()
    return pv
