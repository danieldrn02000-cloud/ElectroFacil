# Checkout Pro: prueba de pago con Preferences

## Alcance y estado

El carrito permite elegir pago en línea y muestra **Pagar con Mercado Pago**. Al pulsar, el backend crea o recupera la preferencia y el navegador abre Mercado Pago en la misma pestaña. Al regresar desde la pasarela se muestra ProcesandoPago para verificar el resultado. El inicio, el reintento y el enlace de recuperación usan la misma pestaña y no requieren ventanas emergentes.

Antes del pago existe un intento de compra con precio y cantidades calculados en el servidor, reserva de inventario y cupo. No hay pedido comercial todavía. El carrito queda bloqueado contra cambios y ofrece Consultar pago en curso. La confirmación verifica con la API privada el estado aprobado, importe exacto, moneda MXN, receptor y referencia; en modo prueba rechaza pagos reales. Solo entonces crea pedido pendiente, detalles, QR, pago virtual, evento y aviso del trabajador en una misma transacción. El stock físico se descuenta al entregar, sin volver a cobrar al cliente.

Webhooks firmados y consultas desde la pantalla pueden confirmar; ambos comparten la misma operación idempotente. La URL de retorno nunca acredita un cobro. Si el cliente cierra la pestaña, el webhook puede crear el pedido. Si el webhook falla, volver al intento permite consultar el resultado. La pantalla consulta cada cinco segundos mientras esté abierta; no se añadió sondeo general de sesiones.

Un rechazo muestra falloPago con volver al carrito, reintentar y cambiar método. Reintentar reutiliza la preferencia vigente y omite el rechazo anterior mientras espera un nuevo resultado. CambioMetodoPago permite cambiar a mostrador después de cerrar el intento y comprobar que no haya un pago aprobado o pendiente de resolución.

**Cancelación manual:** ProcesandoPago permite solicitar la cancelación y liberar reservas cuando se verifica el resultado con el proveedor. Reglas, migración y límites en [Cancelar el proceso de pago](README-cancelar-proceso-pago.md). Al regresar de la pasarela sin pagos registrados, se cierra la preferencia y se libera la reserva sin espera fija, tras comprobarlo con el proveedor. Véase [Regreso sin pagar](README-regreso-sin-pagar.md). Cerrar el sitio sin regresar no dispara por sí solo esta operación. Un resultado remoto incierto mantiene la reserva. La preferencia expira a los treinta minutos y una preferencia vencida no se renueva automáticamente. Los cobros aprobados tardíos que aparezcan después de una liberación se registran para revisión manual.

Se probaron proveedor simulado y PostgreSQL aislado. **No se realizó un cobro de prueba real**: requiere configurar tu cuenta y completar el checkout. No se modificó tu .env ni tu base externa.

## Variables y arranque

El backend utiliza el SDK oficial `mercadopago==3.6.0`, declarado en requirements.txt. Con el entorno virtual activo ejecuta `python -m pip install -r requirements.txt` desde Backend. El frontend usa el paquete oficial `@mercadopago/sdk-react` para mostrar Wallet Brick. Ejecuta `npm install` desde `Frontend/electrofacil-frontend`. Ejemplo sin secretos: `Backend/.env.mercadopago.example`. En tu `.env` privado del backend agrega:

```dotenv
MP_ACCESS_TOKEN=credencial_privada_del_vendedor_de_prueba
MP_COLLECTOR_ID=id_numerico_del_vendedor_de_prueba
MP_WEBHOOK_SECRET=secreto_de_firma_de_webhooks
MP_TEST_MODE=true
MP_FRONTEND_URL=https://TU-TUNEL-5173.usw3.devtunnels.ms
MP_WEBHOOK_URL=https://TU-TUNEL-8000.usw3.devtunnels.ms/checkout/webhook
```

Conserva DATABASE_URL y REGISTRATION_CODE_SECRET (estable, al menos 32 caracteres). Nunca pongas el Access Token ni el secreto de webhook en variables VITE_. Wallet Brick necesita la Public Key en `VITE_MP_PUBLIC_KEY` en el `.env` del frontend. Debe pertenecer a la misma aplicación y ambiente que el Access Token del backend. Reinicia Vite después de cambiarla.

Desde Backend, con el entorno virtual activo:

```powershell
alembic upgrade head
python -m uvicorn app.main:app --reload --port 8000 --loop app.infrastructure.bucle_asyncio:crear_bucle
```

Migración nueva b042c87e032f, posterior a a031b76f921d. Conserva tablas de pago existentes y añade intentos_checkout. El downgrade rechaza eliminar intentos con datos.

Desde Frontend/electrofacil-frontend:

```powershell
npm run dev -- --host 0.0.0.0
```

## Pasos en Mercado Pago Developers y VS Code

1. Entra a Mercado Pago Developers y crea o selecciona tu aplicación para México con Checkout Pro. Usa una aplicación y cuentas separadas para pruebas.
2. En las herramientas de prueba crea vendedor y comprador de México, distintos. Usa las credenciales indicadas por el panel para el vendedor de prueba; MP_COLLECTOR_ID debe ser el ID del receptor de esas credenciales. No uses credenciales de una cuenta distinta. Puedes consultar el ID mediante GET /users/me con el Access Token desde una herramienta local privada; no compartas su valor en el chat.
3. En VS Code, sección Puertos, redirige 8000 y 5173. Ambos deben ser accesibles por HTTPS. El webhook del 8000 necesita visibilidad pública y no puede exigir iniciar sesión en Microsoft. No hay que usar otro servicio de túneles.
4. Copia las URLs exactas de VS Code (no construyas sus nombres a mano) en MP_FRONTEND_URL y MP_WEBHOOK_URL. La terminación regional puede ser usw3.devtunnels.ms. Si el túnel cambia, actualiza el panel y el .env y reinicia el backend.
5. En notificaciones Webhooks de tu aplicación configura la URL HTTPS del backend terminada en /checkout/webhook, selecciona eventos de **Pagos** en el ambiente correspondiente a la prueba y copia su firma secreta a MP_WEBHOOK_SECRET. El endpoint valida x-signature, x-request-id, data.id y antigüedad de cinco minutos; un POST manual sin firma dará 401.
6. Agrega el origen HTTPS del frontend a CORS_ORIGINS. En el .env del frontend conserva API_PROXY_TARGET=http://127.0.0.1:8000 si Vite y FastAPI corren en el mismo equipo. El navegador debe entrar por la URL pública del frontend; así la cookie de sesión y el retorno usan el mismo origen. Configura también DEV_TUNNEL_HOSTS con el hostname exacto del túnel del frontend, sin https:// ni ruta; Vite lo añade a allowedHosts. Hay un ejemplo en Frontend/electrofacil-frontend/.env.mercadopago.example. Reinicia Vite; no habilites cualquier dominio.
7. En una sesión de navegador separada de la cuenta vendedora entra a ElectroFacil por el túnel, inicia sesión como cliente, añade productos y elige una franja futura disponible. El entorno debe tener productos, stock y categorías reales de prueba.
8. Selecciona pago en línea y pulsa Pagar con Mercado Pago. En la misma pestaña usa el comprador de prueba y los datos de tarjeta y titular que el panel/documentación de México indiquen para un resultado aprobado; no uses una tarjeta real ni credenciales del vendedor. La documentación no pudo consultarse desde este entorno por restricción de red, por eso no se incluyen números de tarjeta o valores de prueba sin verificar.
9. Completa el checkout. ElectroFacil debe consultar el pago y mostrar PedidoRealizado; Mercado Pago retorna a ProcesandoPago en la misma pestaña para verificar el resultado. Debe haber un solo pedido con método virtual, pago finalizado, un registro de pago_virtual con payment ID y un aviso al personal.
10. Revisa las entregas de Webhooks en el panel. Un evento de pago válido debe obtener 200. Reenviarlo no debe duplicar pedidos ni reservas. Para probar rechazo usa los datos de prueba indicados por Mercado Pago y revisa falloPago; el rechazo no debe crear un pedido.

La etapa termina al verificar una aprobación de prueba real y su conciliación local. Reembolsos automáticos, conciliación de reservas abandonadas y puesta en producción quedan para etapas posteriores.

## Rutas

- POST /checkout/iniciar: cliente autenticado, carrito/revisión/fecha.
- GET /checkout/{id}: solo propietario; consulta privada del resultado.
- POST /checkout/{id}/reintentar: solo propietario; reutiliza preferencia vigente.
- POST /checkout/webhook: público, firma obligatoria; consulta pago por ID en destino fijo.

El pago usa /checkout/preferences y /v1/payments. No se acepta importe, receptor ni estado financiero desde React. El Access Token solo sale hacia api.mercadopago.com. Los errores no reflejan credenciales ni respuestas completas del proveedor.

## Validación local

Pasaron lint, build, pruebas Node y 15 pruebas Python. PostgreSQL temporal verificó migración ida/vuelta, reserva sin pedido, bloqueo de carrito, propiedad, rechazo, reintento, comprobación de importe, aprobación única y rechazo de webhook sin firma. Chromium probó selección del método, cambio de texto, navegación de pago, espera, rechazo, reintento y navegación al éxito con proveedor simulado.

Instalación manual del SDK y lectura de logs: [SDK y diagnósticos](README-sdk-mercadopago-y-diagnosticos.md).

El retorno de Mercado Pago conserva la comprobación financiera del backend. La pantalla de espera ya no se mantiene abierta simultáneamente a la pasarela: aparece al regresar o al consultar el intento guardado. Se conserva Carrito en el historial antes de salir: Atrás comprueba si hubo pagos y, si no los hubo, recupera el carrito sin proceso de pago activo.

Validación del cambio de navegación: Chromium comprobó inicio, reintento y enlace de recuperación con pasarela simulada, manteniendo una sola pestaña y el payload de carrito esperado. Lint, build y pruebas Node pasaron.

## Pago en línea de pedidos creados en mostrador

Antes de arrancar el backend con estos cambios, aplica la migración desde `Backend` con el entorno virtual activado:

```bash
alembic upgrade head
```

La revisión `f593be2087ad` agrega `intentos_checkout.pedido_objetivo_id` para distinguir un intento de compra nuevo del pago de un pedido existente. No requiere nuevas variables de entorno de Mercado Pago.

- En un pedido pendiente o listo, el cliente puede entrar en **Cambiar método de pago** y abrir Mercado Pago en la misma pestaña.
- El pedido conserva `metodo_pago=fisico` y su reserva de inventario y horario mientras el cobro no esté aprobado. La confirmación privada de Mercado Pago cambia el mismo pedido a `virtual` y el pago a `finalizado`, sin crear otro pedido.
- Si falla el cobro, se puede conservar el pago en mostrador. Primero se cierra el intento y se comprueba que no haya pagos aprobados o pendientes. Si existe un pago pendiente o una respuesta incierta, hay que consultar o cancelar ese intento antes de cobrar en mostrador.
- Si el checkout inicial fue rechazado, **Cambiar método de pago → Cambiar a pago en mostrador** permite crear el pedido físico después de la misma comprobación. Se verifican otra vez el carrito, sus precios, las existencias y el horario; si cambiaron, hay que volver al carrito para confirmar el resumen actualizado.
- Un pedido pagado en línea no muestra el botón de cambio de método. Los intentos existentes sin resolver impiden entregar, cancelar o reprogramar ese pedido hasta conciliar el pago.

Los límites de retiro y prórroga se calculan al marcar listo el pedido: un día hábil para retiro y otro para prórroga, desde la fecha de preparación o la programada, la que ocurra después. Se conserva la hora de Ciudad de México y se omiten sábados y domingos. Un viernes a las 17:00 produce lunes a las 17:00 y martes a las 17:00. Las fechas mostradas incluyen el día abreviado, también al seleccionar una fecha de recolección en el carrito.

## Historial de intentos y correo de pago aprobado

Aplica la revisión `f6a218c905de` con `alembic upgrade head` desde `Backend` antes de iniciar el servidor. Se permite guardar pagos rechazados sin crear un pedido, y los eventos pueden pertenecer a un intento de checkout antes de que Mercado Pago registre un pago.

El historial registra el inicio local, los pagos pendientes, rechazados, cancelados y aprobados observados mediante consultas o webhooks. Cada ID de pago se conserva por separado y las consultas repetidas no duplican su mismo estado y detalle. Los rechazos anteriores permanecen visibles cuando otro intento finalmente se aprueba. Los registros nuevos no reconstruyen automáticamente eventos anteriores que nunca llegaron al sistema.

Un pago aprobado encola un correo con el importe en MXN y la suma de las unidades solicitadas, tanto en compras nuevas como al pagar un pedido existente. El envío usa `RESEND_API_KEY` y `RESEND_FROM_EMAIL`, ya utilizados por los otros correos. La agenda persistente despierta al confirmar la notificación y programa sus reintentos y permite hasta cinco intentos con la misma clave de envío; un fallo de correo no revierte el pago ni crea otro pedido. Las cancelaciones también quedan como avisos pendientes del cliente hasta que las reconoce en Mis pedidos.


## Botón oficial del carrito

Al elegir pago en línea se muestra Wallet Brick del SDK oficial, en lugar del botón propio de la tienda. Usa el esquema `redirectMode: self`: la pasarela continúa en la misma pestaña. La preferencia se crea en el callback `onSubmit`, únicamente al pulsar el botón; seleccionar la opción o completar el horario no reserva stock ni inicia un checkout.

En `Frontend/electrofacil-frontend/.env` configura:

```dotenv
VITE_MP_PUBLIC_KEY=TU_PUBLIC_KEY_DE_MERCADO_PAGO
```

Esta clave es pública; el Access Token sigue exclusivamente en el backend. Sin la Public Key, el carrito informa que el pago en línea no está disponible y permite elegir mostrador. El control queda inactivo hasta completar un horario válido y tener productos disponibles. Los errores técnicos del SDK se registran en la consola del navegador.

La referencia técnica de esta integración es [Wallet Brick: preferencia en onSubmit](https://github.com/mercadopago/sdk-js/blob/main/docs/bricks/wallet.md). El aspecto y la marca los dibuja el SDK; no se reemplazan por una imagen de un botón.
