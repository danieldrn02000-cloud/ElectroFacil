import os
import mercadopago
from mercadopago.config import RequestOptions
from mercadopago.errors.exceptions import MercadoPagoError
from app.domain.policies.error_checkout import ErrorCheckout
from app.adapters.outbound.pagos.diagnostico import fallo

# SDK oficial: límites explícitos y sin reintentos automáticos de escrituras con resultado incierto.
class MercadoPago:
    def __init__(self, sdk=None): self._sdk=sdk

    def _cliente(self):
        if self._sdk is not None: return self._sdk
        token=os.getenv('MP_ACCESS_TOKEN','')
        if not token:
            raise fallo('MP_CONFIG_TOKEN','configurar_sdk','El pago en línea no está disponible por ahora.',detalle='Falta MP_ACCESS_TOKEN.')
        return mercadopago.SDK(token,request_options=RequestOptions(connection_timeout=20.0,max_retries=0))

    def _operar(self, operacion, funcion):
        mensaje=('No pudimos abrir Mercado Pago. Inténtalo nuevamente.' if operacion=='crear_preferencia'
            else 'No pudimos comprobar tu pago todavía. Volveremos a consultar su resultado.')
        try:
            resultado=funcion(self._cliente())
        except ErrorCheckout: raise
        except MercadoPagoError as e:
            raise fallo('MP_API_ERROR' if e.status_code else 'MP_CONNECTION_ERROR',operacion,mensaje,
                estado=e.status_code,cuerpo=e.response,error=e) from None
        except Exception as e:
            raise fallo('MP_SDK_EXCEPTION',operacion,mensaje,error=e) from None
        if not isinstance(resultado,dict) or not isinstance(resultado.get('status'),int):
            raise fallo('MP_INVALID_RESPONSE',operacion,mensaje)
        estado=resultado['status'];cuerpo=resultado.get('response')
        if not 200<=estado<300:
            raise fallo('MP_API_ERROR',operacion,mensaje,estado=estado,cuerpo=cuerpo)
        if not isinstance(cuerpo,dict):
            raise fallo('MP_INVALID_RESPONSE',operacion,mensaje,estado=estado)
        return cuerpo

    def crear(self, intento, correo):
        from datetime import datetime, timedelta, timezone
        base = os.getenv('MP_FRONTEND_URL','').rstrip('/')
        webhook = os.getenv('MP_WEBHOOK_URL','')
        if not base.startswith('https://') or not webhook.startswith('https://'):
            raise fallo('MP_CONFIG_URLS','crear_preferencia','El pago en línea no está disponible por ahora.',detalle='MP_FRONTEND_URL y MP_WEBHOOK_URL requieren HTTPS.')
        regreso = f'{base}/ProcesandoPago/{intento.id}'
        datos = {'items': [{'id':str(i['producto_id']), 'title':i['nombre'], 'quantity':i['cantidad'],
            'unit_price':float(i['precio']), 'currency_id':'MXN'} for i in intento.items],
            'external_reference':intento.id, 'payer':{'email':correo}, 'notification_url':webhook,
            'back_urls':{k:regreso for k in ['success','failure','pending']}, 'auto_return':'approved',
            'payment_methods':{'excluded_payment_types':[{'id':'ticket'},{'id':'bank_transfer'}]},
            'expires':True,'expiration_date_to':(datetime.now(timezone.utc)+timedelta(minutes=30)).isoformat()}
        opciones=RequestOptions(connection_timeout=20.0,max_retries=0,custom_headers={'x-idempotency-key':intento.id})
        resultado=self._operar('crear_preferencia',lambda sdk:sdk.preference().create(datos,opciones))
        from urllib.parse import urlparse
        url=urlparse(resultado.get('init_point',''))
        if url.scheme!='https' or not any(url.hostname==d or (url.hostname or '').endswith('.'+d) for d in ['mercadopago.com.mx','mercadopago.com']):
            raise fallo('MP_INVALID_CHECKOUT_URL','crear_preferencia','No pudimos abrir la página de pago. Inténtalo más tarde.')
        return resultado

    def pagos(self, referencia):
        resultado=self._operar('buscar_pagos',lambda sdk:sdk.payment().search({'sort':'date_created','criteria':'desc','external_reference':referencia}))
        if not isinstance(resultado.get('results'),list):
            raise fallo('MP_INVALID_SEARCH','buscar_pagos','No pudimos comprobar tu pago todavía. Volveremos a consultar su resultado.')
        return resultado['results']

    def pago(self, id):
        return self._operar('consultar_pago',lambda sdk:sdk.payment().get(str(int(id))))
