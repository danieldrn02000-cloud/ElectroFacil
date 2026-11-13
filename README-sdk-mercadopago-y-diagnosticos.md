# SDK oficial y diagnósticos de Checkout Pro

## Instalar desde terminal

La biblioteca se instala en el **backend**, dentro del entorno virtual que utiliza FastAPI. No se instala con npm ni en React. Desde la raíz del proyecto, en PowerShell:

```powershell
cd Backend
# Activa tu entorno virtual habitual. Si se llama .venv y está dentro de Backend:
.\.venv\Scripts\Activate.ps1
python -m pip install mercadopago==3.6.0
python -m pip show mercadopago
```

Si el entorno está en otra carpeta, adapta solo la ruta de activación. Alternativamente, instala todas las dependencias declaradas:

```powershell
python -m pip install -r requirements.txt
```

Reinicia FastAPI después de instalar. Este cambio no requiere una migración nueva; conserva las variables MP_ACCESS_TOKEN, MP_COLLECTOR_ID, MP_WEBHOOK_SECRET y las URLs del túnel ya documentadas. No pongas credenciales en variables VITE_.

## Uso y motivos

`Backend/app/adapters/outbound/pagos/mercado_pago.py` utiliza `mercadopago.SDK`, `preference().create()`, `payment().search()` y `payment().get()`. Se conserva el contrato del adaptador para no cambiar el flujo comercial del carrito.

`RequestOptions` fija timeout de 20 segundos, cero reintentos automáticos y la clave estable del intento al crear la preferencia. Un timeout no prueba que la operación haya fallado: se conserva el intento y la consulta posterior recupera su resultado. El SDK no sustituye la comprobación de importe, moneda, receptor y referencia, ni la validación de firma de webhooks.

Se comprueban tanto `status` y `response` como las excepciones del SDK. Un HTTP 400 no se interpreta como una excepción de Python obligatoria ni como una búsqueda vacía. Un fallo de conexión, una estructura inválida y una configuración incompleta se distinguen mediante códigos de diagnóstico.

## Dónde mirar el problema

**Frontend:** abre F12 → Console/Consola, conserva los registros si navegarás y filtra por `[ElectroFacil][Checkout]`. Encontrarás un objeto con:

- Operación de la aplicación: iniciar, consultar o reintentar.
- Estado HTTP de tu backend y estado HTTP del proveedor cuando existe.
- Código de diagnóstico, error de Mercado Pago y códigos de causas.
- Parámetros mencionados por el proveedor, seleccionados de una lista cerrada, como auto_return, back_urls o expiration_date_to.
- Referencia de correlación, tipo de excepción e información de configuración permitida, sin valores secretos.

**Backend:** revisa la terminal de FastAPI y busca `checkout_error` o la misma referencia. El logger `electrofacil.checkout` registra JSON con esos datos y ubicación del fallo (archivo, línea y función). Si el SDK aporta un request ID del proveedor también se conserva. No se registran objetos request/response completos, headers, cookies, tarjetas, correos, Access Tokens ni el mensaje crudo de una excepción de transporte.

Los detalles financieros no aparecen en la pantalla. La interfaz informa, por ejemplo, que no se pudo abrir Mercado Pago, reabrir el pago o comprobar aún su resultado. Cerrar o abandonar una consulta del navegador con AbortController no genera un error de diagnóstico.

## Interpretar los códigos

| Código / dato | Qué revisar |
| --- | --- |
| CHECKOUT_CONFIG_MISSING / MP_CONFIG_TOKEN | La variable indicada por detalle no está definida en el proceso del backend. |
| CHECKOUT_CONFIG_URLS / MP_CONFIG_URLS | Retorno y webhook necesitan HTTPS y los dominios actuales del túnel. |
| MP_API_ERROR con 400/422 | Códigos de causas y campos de validación de la preferencia. |
| MP_API_ERROR con 401/403 | Credencial, ambiente y permisos de la aplicación vendedora. |
| MP_API_ERROR con 429 | Límite de solicitudes del proveedor. |
| MP_API_ERROR con 5xx | Servicio del proveedor; consultar resultado antes de repetir una escritura. |
| MP_CONNECTION_ERROR | Conexión o timeout del SDK; no equivale a pago rechazado. |
| MP_SDK_EXCEPTION | Fallo inesperado del SDK/transporte; tipo y ubicación en el backend. |
| MP_INVALID_RESPONSE / MP_INVALID_SEARCH | Respuesta que no cumple la estructura esperada; no confundir con cero pagos. |
| MP_INVALID_CHECKOUT_URL | Enlace de pasarela ausente o fuera de los dominios HTTPS permitidos. |
| MP_LIVE_MODE_MISMATCH / MP_COLLECTOR_MISMATCH / MP_REFERENCE_MISMATCH / MP_CURRENCY_MISMATCH / MP_AMOUNT_MISMATCH | El campo exacto y los valores esperado/recibido aparecen en diferencias. HTTP 409, sin reintento automático. |
| CHECKOUT_NETWORK_ERROR | El navegador no recibió respuesta: revisar Vite, backend y túnel. |

Ejemplo de lectura: backend HTTP 502 + proveedor HTTP 401 + MP_API_ERROR en buscar_pagos significa que la consulta privada fue rechazada; busca la referencia en el backend y revisa credenciales. El HTTP 503 de tu aplicación no significa que Mercado Pago devolviera también 503.

No copies archivos .env, tokens ni cabeceras de autenticación al compartir diagnósticos. Los logs seleccionan códigos y nombres de campos en lugar de copiar el mensaje libre de la API, que puede contener datos privados.

## Validación

Se instaló 3.6.0 en el entorno virtual local de pruebas. Pruebas con el SDK real y transporte simulado comprobaron preferencia, clave de idempotencia, timeout, reintentos, búsquedas, HTTP de error sin excepción, excepción de conexión y respuestas inválidas. También se comprobó que valores sensibles de ejemplo no aparezcan en logs. Pruebas Node verificaron el filtrado del diagnóstico y Chromium confirmó consola técnica junto a una interfaz sin información de infraestructura.

No se enviaron solicitudes financieras reales ni se ejecutaron reembolsos. La prueba real de pago sigue requiriendo tus credenciales y cuentas de prueba.

Los diagnósticos financieros por campo, la clasificación HTTP y la espera máxima de un minuto se detallan en [Diagnósticos de confirmación](README-diagnosticos-confirmacion-pago.md). Las discrepancias ya no se agrupan como MP_PAYMENT_MISMATCH ni se reintentan indefinidamente.
