from decimal import Decimal, ROUND_HALF_UP


MINIMO_PAGO_EN_LINEA = Decimal('10.00')


def comision_mercado_pago(subtotal):
    return (subtotal * Decimal('0.035') + Decimal('4.00')).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

# Una redirección, un webhook o un importe enviado por el navegador no acreditan el cobro.
#comprueba:
            #el ambiente de prueba si MP_TEST_MODE es true, la referencia del intento
            #la cuenta receptora mediante mp_collector id y el importe exacto 
class DiscrepanciaPago(ValueError):
    def __init__(self, diferencias):
        super().__init__('El pago necesita revisión antes de confirmar tu pedido. No vuelvas a pagar.')
        self.diferencias=diferencias
        self.codigo=diferencias[0]['codigo']


def validar_pago(pago, referencia, total, receptor, solo_pruebas=True):
    from decimal import InvalidOperation
    diferencias=[]
    def agregar(campo,codigo,esperado,recibido):
        diferencias.append({'campo':campo,'codigo':codigo,'esperado':esperado,'recibido':recibido})
    if solo_pruebas and pago.get('live_mode') is not False:
        actual=pago.get('live_mode')
        agregar('live_mode','MP_LIVE_MODE_MISMATCH',False,actual if type(actual) is bool else None)
    if pago.get('external_reference')!=referencia:
        # Mantener solo UUIDs como referencias observadas; no copiar textos arbitrarios del proveedor.
        from uuid import UUID
        try: actual=str(UUID(str(pago.get('external_reference'))))
        except (ValueError,TypeError): actual=None
        agregar('external_reference','MP_REFERENCE_MISMATCH',str(referencia),actual)
    if str(pago.get('collector_id'))!=str(receptor):
        actual=str(pago.get('collector_id',''))
        esperado=str(receptor or '')
        agregar('collector_id','MP_COLLECTOR_MISMATCH',esperado if esperado.isdigit() else None,actual if actual.isdigit() else None)
    if pago.get('currency_id')!='MXN':
        actual=pago.get('currency_id')
        agregar('currency_id','MP_CURRENCY_MISMATCH','MXN',actual if isinstance(actual,str) and len(actual)==3 and actual.isalpha() else None)
    try:
        importe=Decimal(str(pago.get('transaction_amount')))
        valido=importe.is_finite() and importe==total
    except (InvalidOperation,ValueError,TypeError): importe=None;valido=False
    if not valido:
        agregar('transaction_amount','MP_AMOUNT_MISMATCH',str(total),str(importe) if importe is not None and importe.is_finite() else None)
    if diferencias: raise DiscrepanciaPago(diferencias)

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
