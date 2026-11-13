import json
import logging
import os
import re
import traceback
from pathlib import Path
from uuid import uuid4
from app.domain.policies.error_checkout import ErrorCheckout

logger=logging.getLogger('electrofacil.checkout')

# Solo identificadores/códigos acotados: no almacenar headers, tokens, correos ni cuerpos completos.
def codigo_seguro(valor):
    texto=str(valor) if isinstance(valor,(str,int)) else ''
    if any(secreto and secreto in texto for secreto in [os.getenv('MP_ACCESS_TOKEN'),os.getenv('MP_WEBHOOK_SECRET'),os.getenv('REGISTRATION_CODE_SECRET')]): return None
    if texto.isdigit() and len(texto)>10: return None
    return texto if re.fullmatch(r'[A-Za-z0-9_.:-]{1,100}',texto) else None

def clasificar(codigo, estado):
    if codigo in {'MP_CONNECTION_ERROR','MP_TIMEOUT'}: return (504 if codigo=='MP_TIMEOUT' else 503),True
    if codigo=='MP_API_ERROR':
        if estado==429: return 429,True
        if estado in {408,423,424} or (isinstance(estado,int) and estado>=500): return 502,True
        return 502,False
    if codigo.endswith('_MISMATCH') or codigo in {'MP_CANCEL_UNCERTAIN','MP_PREFERENCE_NOT_EXPIRED','MP_CANCEL_UNKNOWN_PREFERENCE','MP_LATE_APPROVAL'}: return 409,False
    if 'CONFIG' in codigo: return 500,False
    return 502,False


def fallo(codigo, operacion, mensaje, *, estado=None, cuerpo=None, error=None, detalle=None, diferencias=None):
    cuerpo=cuerpo if isinstance(cuerpo,dict) else {}
    causas=cuerpo.get('cause',[])
    causas=causas if isinstance(causas,list) else []
    datos={'referencia':str(uuid4()),'codigo':codigo,'operacion':operacion,'http_status':estado,
        'mp_error':codigo_seguro(cuerpo.get('error')),
        'causas':[c for causa in causas[:10] if isinstance(causa,dict) and (c:=codigo_seguro(causa.get('code')))],
        'excepcion':type(error).__name__ if error else None}
    textos=[str(cuerpo.get('message',''))]+[str(c.get('description','')) for c in causas[:10] if isinstance(c,dict)]
    campos=['auto_return','back_urls','notification_url','external_reference','payer','items','unit_price','quantity','currency_id','expiration_date_to','expiration_date_from','access_token']
    datos['campos']=[campo for campo in campos if any(re.search(r'(?<![a-zA-Z_])'+campo+r'(?![a-zA-Z_])',t) for t in textos)]
    datos['request_id_proveedor']=codigo_seguro(getattr(error,'request_id',None))
    http_status,reintentable=clasificar(codigo,estado)
    datos['reintentable']=reintentable
    if diferencias: datos['diferencias']=diferencias
    if detalle: datos['detalle']=detalle
    # Capturar ubicación sin imprimir el mensaje de la excepción, que puede contener URLs o secretos.
    ubicacion=[f'{Path(f.filename).name}:{f.lineno}:{f.name}' for f in traceback.extract_tb(error.__traceback__)[-6:]] if error else []
    logger.error('checkout_error %s',json.dumps({**datos,'ubicacion':ubicacion},ensure_ascii=False))
    return ErrorCheckout(mensaje,datos,http_status,reintentable)


def discrepancia(error, operacion='confirmar_pago'):
    return fallo(error.codigo,operacion,str(error),diferencias=error.diferencias)
