import json
import os
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

# API privada con destino fijo, timeout y errores sin credenciales ni cuerpos del proveedor.
class MercadoPago:
    def solicitar(self, metodo, ruta, datos=None, clave=None):
        token = os.getenv('MP_ACCESS_TOKEN', '')
        if not token: raise RuntimeError('Configura MP_ACCESS_TOKEN en el backend.')
        cabeceras = {'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'}
        if clave: cabeceras['X-Idempotency-Key'] = clave
        solicitud = Request('https://api.mercadopago.com'+ruta,
            data=json.dumps(datos).encode() if datos is not None else None, headers=cabeceras, method=metodo)
        try:
            with urlopen(solicitud, timeout=20) as respuesta: return json.load(respuesta)
        except (HTTPError, URLError, TimeoutError) as e:
            raise RuntimeError('Mercado Pago no respondió correctamente. Reintenta la consulta sin repetir el cobro.') from e

    def crear(self, intento, correo):
        from datetime import datetime, timedelta, timezone
        base = os.getenv('MP_FRONTEND_URL','').rstrip('/')
        webhook = os.getenv('MP_WEBHOOK_URL','')
        if not base.startswith('https://') or not webhook.startswith('https://'):
            raise RuntimeError('Configura MP_FRONTEND_URL y MP_WEBHOOK_URL con URLs HTTPS públicas.')
        regreso = f'{base}/ProcesandoPago/{intento.id}'
        datos = {'items': [{'id':str(i['producto_id']), 'title':i['nombre'], 'quantity':i['cantidad'],
            'unit_price':float(i['precio']), 'currency_id':'MXN'} for i in intento.items],
            'external_reference':intento.id, 'payer':{'email':correo}, 'notification_url':webhook,
            'back_urls':{k:regreso for k in ['success','failure','pending']}, 'auto_return':'approved',
            'payment_methods':{'excluded_payment_types':[{'id':'ticket'},{'id':'bank_transfer'}]},
            'expires':True,'expiration_date_to':(datetime.now(timezone.utc)+timedelta(minutes=30)).isoformat()}
        resultado=self.solicitar('POST','/checkout/preferences',datos,intento.id)
        from urllib.parse import urlparse
        url=urlparse(resultado.get('init_point',''))
        if url.scheme!='https' or not any(url.hostname==d or (url.hostname or '').endswith('.'+d) for d in ['mercadopago.com.mx','mercadopago.com']):
            raise RuntimeError('Mercado Pago devolvió un enlace de pago inesperado.')
        return resultado

    def pagos(self, referencia):
        return self.solicitar('GET','/v1/payments/search?sort=date_created&criteria=desc&external_reference='+referencia)['results']

    def pago(self, id): return self.solicitar('GET','/v1/payments/'+str(int(id)))
