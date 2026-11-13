from decimal import Decimal

# Una redirección, un webhook o un importe enviado por el navegador no acreditan el cobro.
#comprueba:
            #el ambiente de prueba si MP_TEST_MODE es true, la referencia del intento
            #la cuenta receptora mediante mp_collector id y el importe exacto 
def validar_pago(pago, referencia, total, receptor, solo_pruebas=True):
    if solo_pruebas and pago.get('live_mode') is not False:
        raise ValueError('Solo se admiten pagos de prueba en esta configuración.')
    
    if (pago.get('external_reference')!=referencia or str(pago.get('collector_id'))!=str(receptor)
        or pago.get('currency_id')!='MXN' or Decimal(str(pago.get('transaction_amount',0)))!=total):
        raise ValueError('El pago no coincide con el intento de compra.')

# Firma del manifiesto publicado por Mercado Pago; tolerancia acotada para reenvíos inmediatos.
def firma_valida(id, request_id, signature, secreto, ahora):
    import hashlib
    import hmac
    
    campos=dict(p.strip().split('=',1) for p in signature.split(',') if '=' in p)
    ts=campos.get('ts','')
    try:
        segundos=int(ts);segundos=segundos/1000 if segundos>10**12 else segundos
        if abs(ahora-segundos)>300: return False
    except ValueError: return False
    
    manifiesto=f'id:{id.lower()};request-id:{request_id};ts:{ts};'
    esperado=hmac.new(secreto.encode(),manifiesto.encode(),hashlib.sha256).hexdigest()
    
    return bool(id.isdigit() and request_id and secreto and hmac.compare_digest(campos.get('v1',''),esperado))
