# Diagnósticos de confirmación de pago y espera acotada

## Encontrar la discrepancia exacta

En F12 → Consola, filtra `[ElectroFacil][Checkout]`. El diagnóstico incluye `codigo`, `reintentable`, `diferencias` y `referencia`. La terminal de FastAPI registra `checkout_error` con la misma referencia. Las diferencias contienen únicamente el campo financiero y los valores esperado/recibido filtrados; no se copian credenciales, correos, tarjetas ni cuerpos completos del proveedor.

| Código | Campo | Comparación |
| --- | --- | --- |
| MP_LIVE_MODE_MISMATCH | live_mode | Si MP_TEST_MODE=true, se espera el booleano false. |
| MP_COLLECTOR_MISMATCH | collector_id | Debe ser la cuenta receptora configurada en MP_COLLECTOR_ID. |
| MP_REFERENCE_MISMATCH | external_reference | Debe ser el UUID del intento de compra. |
| MP_CURRENCY_MISMATCH | currency_id | Debe ser MXN. |
| MP_AMOUNT_MISMATCH | transaction_amount | Debe coincidir exactamente con el total guardado. |

Se informan todas las diferencias encontradas, no solo la primera. El código principal corresponde a la primera. `recibido: null` indica que el dato falta o no tiene un formato seguro/válido para imprimir; no significa que haya pasado la comprobación. Un importe ausente, mal formado, infinito o NaN se diagnostica como importe inválido en lugar de causar un error sin identificar.

Ejemplo: `MP_LIVE_MODE_MISMATCH`, campo live_mode, esperado false y recibido true identifica una diferencia de ambiente. El código no modifica MP_TEST_MODE ni omite la validación. Primero determina si el pago corresponde al entorno que pretendías utilizar.

## Cómo comprobar live_mode manualmente

El valor es parte del **pago devuelto por Mercado Pago**, no de tu .env ni del comprobante visual. Necesitas el ID del pago, no el de preferencia o pedido local.

Desde Backend, con el entorno virtual activado y el .env privado configurado:

```powershell
python -c "import os,mercadopago; from dotenv import load_dotenv; load_dotenv('.env'); r=mercadopago.SDK(os.environ['MP_ACCESS_TOKEN']).payment().get('REEMPLAZA_CON_ID_DEL_PAGO'); print('HTTP:',r['status']); print('live_mode:',r['response'].get('live_mode'))"
```

Si HTTP es 200 y el valor es `False`, el pago está identificado por la API como prueba; `True` indica modo real. Si falta el campo o la consulta falla, no concluyas que es false. No compartas el token ni el archivo .env. Alternativamente consulta GET https://api.mercadopago.com/v1/payments/ID_DEL_PAGO desde Postman, con Authorization Bearer privado, y revisa live_mode en la respuesta.

Para revisar la cuenta receptora, compara collector_id del mismo pago con MP_COLLECTOR_ID y con el id obtenido en GET /users/me usando el mismo token del backend. Reinicia FastAPI si corriges el .env; después pulsa Consultar estado sobre el intento existente. No hagas otro pago para resolver una discrepancia local.

## HTTP y reintentos

| Situación | HTTP del backend | Reintento automático |
| --- | --- | --- |
| Discrepancia financiera | 409 | No |
| Configuración incompleta | 500 | No |
| Credencial/permisos/parámetros rechazados por MP | 502 | No |
| Estructura inesperada o error desconocido del SDK | 502 | No |
| Error de conexión | 503 | Sí, acotado |
| Timeout | 504 | Sí, acotado |
| MP devuelve 429 | 429 | Sí, acotado |
| MP devuelve 408/423/424 o 5xx | 502 | Sí, acotado |

`estadoProveedor` conserva el HTTP de Mercado Pago; es independiente de `estadoHttp`, que corresponde a ElectroFacil. Un rechazo de credenciales de MP no se convierte en un 401 de tu sesión ni cierra la sesión del cliente.

Consulta, webhook y cancelación conservan el mismo diagnóstico financiero; ya no convierten la misma discrepancia en 503 y 409 según el recorrido. El SDK comprueba tanto status/response como excepciones. Las excepciones reales de requests Timeout y ConnectionError también se clasifican; un error de certificado TLS requiere revisión y no se repite automáticamente.

## Pantalla y conciliación

La pantalla consulta pendientes y errores transitorios cada cinco segundos durante un máximo de un minuto por ciclo. Tiene un timeout independiente: incluso una petición atascada puede dejar de bloquear la interfaz. Ante error permanente, se detiene inmediatamente. Desaparece el spinner y se ofrecen Consultar estado y Volver al inicio, sin mostrar códigos ni valores de comparación en la pantalla.

Consultar estado inicia un nuevo ciclo explícito, útil después de corregir el backend. Solo la primera petición de ese ciclo lleva `revisar=true`; las siguientes no reactivan automáticamente una revisión permanente. El webhook continúa confirmando pagos aunque la pantalla esté pausada.

Al alcanzar un minuto **no se cancela el cobro, no se declara rechazado y no se liberan reservas**. Se detiene únicamente la espera del navegador. La cancelación real continúa requiriendo su botón y verificaciones independientes.

Si el conciliador de cancelaciones encuentra un error permanente, deja el intento en revision y conserva sus reservas, evitando repetir cada quince segundos una solicitud que requiere corrección. Una consulta manual puede retomarlo después de corregir la causa. Un pago aprobado tardíamente de un intento con reservas ya liberadas conserva su revisión manual: el botón no crea un pedido sin stock ni lo cobra otra vez.

No se añadieron migraciones ni dependencias. Las pruebas utilizan SDK/transporte simulados y transacciones SQLite aisladas; no se consultó ni modificó tu pago real.

Verificación: pasaron 35 pruebas Python, lint/build y cuatro archivos de pruebas Node. Chromium, con reloj y proveedor simulados, verificó pausa inmediata de error permanente, reintento temporal, límite de un minuto para pendientes, ausencia de cancelación automática y recuperación manual del pedido.
