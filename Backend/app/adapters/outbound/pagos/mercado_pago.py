from requests.exceptions import Timeout, ConnectionError, SSLError
from decimal import Decimal
import os
import mercadopago
from mercadopago.config import RequestOptions
from mercadopago.errors.exceptions import MercadoPagoError
from app.domain.policies.error_checkout import ErrorCheckout
from app.adapters.outbound.pagos.diagnostico import fallo

# SDK oficial: límites explícitos y sin reintentos automáticos de escrituras con resultado incierto.
#es un adaptador externo. Conoce al SDK y la estructura de las respuestas de MP. No modifica la BD
class MercadoPago:
    #constructor, permite recibir una instancia del SDK
    #en el funcionamiento normal no se entrega ninguna, por lo que el adaptador contruye su propio cliente
    def __init__(self, sdk=None):
        self._sdk=sdk

    #obtener el SDK configurado
    def _cliente(self):
        #comprueba si se recibió un SDK en el contructor, si es asi lo devuelve
        if self._sdk is not None:
            return self._sdk
        
        #Si no, lee el token de acceso
        token=os.getenv('MP_ACCESS_TOKEN','')
        if not token:
            raise fallo('MP_CONFIG_TOKEN','configurar_sdk','El pago en línea no está disponible por ahora.',detalle='Falta MP_ACCESS_TOKEN.')
        
        #crea el SDK configurado, se fija timeout de 20 segundos, cero reintentos automaticos 
        return mercadopago.SDK(token,request_options=RequestOptions(connection_timeout=20.0,max_retries=0))

    #ejecutar y validar cualquer llamada, concentra el maneja comun de las operaciones del SDK
    def _operar(self, operacion, funcion):
        #prepara un mensaje comprensible para el usuario
        mensaje=('No pudimos abrir Mercado Pago. Inténtalo nuevamente.' if operacion=='crear_preferencia'
            else 'No pudimos comprobar tu pago todavía. Volveremos a consultar su resultado.')
        
        try:
            #ejecuta la función con el cliente del SDK
            resultado=funcion(self._cliente())
        #captura de excepciones
        except ErrorCheckout: raise
        except MercadoPagoError as e:
            raise fallo('MP_API_ERROR' if e.status_code else 'MP_CONNECTION_ERROR',operacion,mensaje,
                estado=e.status_code,cuerpo=e.response,error=e) from None
        except SSLError as e:
            raise fallo('MP_TLS_ERROR',operacion,mensaje,error=e) from None
        except Timeout as e:
            raise fallo('MP_TIMEOUT',operacion,mensaje,error=e) from None
        except ConnectionError as e:
            raise fallo('MP_CONNECTION_ERROR',operacion,mensaje,error=e) from None
        except Exception as e:
            raise fallo('MP_SDK_EXCEPTION',operacion,mensaje,error=e) from None
        if not isinstance(resultado,dict) or not isinstance(resultado.get('status'),int):
            raise fallo('MP_INVALID_RESPONSE',operacion,mensaje)

        #comprueba el estado HTTP
        estado=resultado['status'];cuerpo=resultado.get('response')
        if not 200<=estado<300:
            raise fallo('MP_API_ERROR',operacion,mensaje,estado=estado,cuerpo=cuerpo)
        
        if not isinstance(cuerpo,dict):
            raise fallo('MP_INVALID_RESPONSE',operacion,mensaje,estado=estado)
        return cuerpo #devuelve unicamente el contenido util

    #Crea la preferencia, construye la configuración de checkout pro a partir del intento guardado en ElectroFacil
    def crear(self, intento, correo):
        from datetime import datetime, timedelta, timezone

        #obtiene direccion del frontend y direccion que recibirá las notificaciones
        base = os.getenv('MP_FRONTEND_URL','').rstrip('/')
        webhook = os.getenv('MP_WEBHOOK_URL','')
        if not base.startswith('https://') or not webhook.startswith('https://'):
            raise fallo('MP_CONFIG_URLS','crear_preferencia','El pago en línea no está disponible por ahora.',detalle='MP_FRONTEND_URL y MP_WEBHOOK_URL requieren HTTPS.')

        #depues construye una URL de regreso, adjuntando la id del intento, que permite recuperar la compra pendiente cuando el cliente regresa
        regreso = f'{base}/ProcesandoPago/{intento.id}'
        items = [{'id':str(i['producto_id']), 'title':i['nombre'], 'quantity':i['cantidad'],
                  'unit_price':float(i['precio']), 'currency_id':'MXN'} for i in intento.items]
        subtotal = sum(Decimal(i['precio']) * i['cantidad'] for i in intento.items)
        # Usar los importes guardados conserva el total de cada intento al recuperar o reintentar.
        comision = intento.total - subtotal
        if comision < 0:
            raise fallo('MP_CHECKOUT_AMOUNT_INCONSISTENT', 'crear_preferencia',
                        'El importe del pago requiere revisión del personal.')
        if comision > 0:
            items.append({'id':'comision-mercado-pago', 'title':'Comisión de Mercado Pago',
                          'quantity':1, 'unit_price':float(comision), 'currency_id':'MXN'})

        datos = {'items': items,
            #external reference relaciona el pago con el intento local
            'external_reference':intento.id, 
            'payer':{'email':correo},#informacion del comprador
            'notification_url':webhook, #dirección del webhook
            'back_urls':{k:regreso for k in ['success','failure','pending']}, #direcciones de regreso segun el estado
            'payment_methods':{'excluded_payment_types':[{'id':'ticket'},{'id':'bank_transfer'}]}, #excluir pagos con ticket y transferencias
            'expires':True,'expiration_date_to':(datetime.now(timezone.utc)+timedelta(minutes=30)).isoformat()} #limita la viegecia de la preferencia a media hora

        #se utiliza sdk.preference.create. Se envia el id del intento como x-idempotency-key, proporcionando una clave estable a la solicitud
        opciones=RequestOptions(connection_timeout=20.0,max_retries=0,custom_headers={'x-idempotency-key':intento.id}) 
        resultado=self._operar('crear_preferencia',lambda sdk:sdk.preference().create(datos,opciones)) #se envian datos y opcioes
        
        from urllib.parse import urlparse
        #se revisa init point, que es la dirección para abrir la pasarela
        url=urlparse(resultado.get('init_point',''))
        #comprueba direccion con https y dominios permitidos de mercado pago
        if url.scheme!='https' or not any(url.hostname==d or (url.hostname or '').endswith('.'+d) for d in ['mercadopago.com.mx','mercadopago.com']):
            raise fallo('MP_INVALID_CHECKOUT_URL','crear_preferencia','No pudimos abrir la página de pago. Inténtalo más tarde.')
        return resultado

    #buscar pagos de un intento, recibe la referencia
    def pagos(self, referencia):
        #busca los pagos vinculados al intento, una preferencia puede tener varios intentos de pago
        resultado=self._operar('buscar_pagos',
        lambda sdk:sdk.payment().search({'sort':'date_created','criteria':'desc','external_reference':referencia}))
        
        if not isinstance(resultado.get('results'),list):
            raise fallo('MP_INVALID_SEARCH','buscar_pagos','No pudimos comprobar tu pago todavía. Volveremos a consultar su resultado.')
        return resultado['results']

    #consulta un pago concreto segun id
    def pago(self, id):
        return self._operar('consultar_pago',lambda sdk:sdk.payment().get(str(int(id))))

    # Recorrer todos los pagos: una primera página incompleta no autoriza liberar reservas.
    def pagos_cancelacion(self, referencia):
        pagos=[]
        while True:
            #se busca la respuesta 
            respuesta=self._operar('buscar_pagos_cancelacion',lambda sdk:sdk.payment().search(
                {'external_reference':referencia,'sort':'date_created','criteria':'desc','limit':50,'offset':len(pagos)}))
            
            filas=respuesta.get('results');total=respuesta.get('paging',{}).get('total')
            if not isinstance(filas,list) or not isinstance(total,int) or (not filas and len(pagos)<total):
                raise fallo('MP_INCOMPLETE_PAYMENTS','cancelar_checkout','No pudimos confirmar la cancelación. Las reservas se conservan.')
            
            pagos.extend(filas)
            if len(pagos)>=total: return pagos

    # 
    def expirar_preferencia(self, id, referencia):
        from datetime import datetime, timedelta, timezone
        ahora=datetime.now(timezone.utc)
        self._operar('expirar_preferencia',lambda sdk:sdk.preference().update(str(id),
            {'expires':True,'expiration_date_to':(ahora-timedelta(seconds=1)).isoformat()}))
        resultado=self._operar('verificar_preferencia',lambda sdk:sdk.preference().get(str(id)))
        try:
            valor=resultado.get('expiration_date_to')
            if not isinstance(valor,str): raise ValueError('Fecha de vencimiento ausente.')
            fecha=datetime.fromisoformat(valor.replace('Z','+00:00'))
            valida=resultado.get('expires') is True and fecha.tzinfo and fecha<=ahora and resultado.get('external_reference')==referencia
        except (KeyError,ValueError,TypeError): valida=False
        if not valida:
            raise fallo('MP_PREFERENCE_NOT_EXPIRED','cancelar_checkout','No pudimos impedir nuevos pagos. Las reservas se conservan.')

    def cancelar_pago(self,id,clave):
        opciones=RequestOptions(connection_timeout=20.0,max_retries=0,custom_headers={'x-idempotency-key':clave})
        self._operar('cancelar_pago',lambda sdk:sdk.payment().update(str(id),{'status':'cancelled'},opciones))
        return self.pago(id)
