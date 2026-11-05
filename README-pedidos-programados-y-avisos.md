# Pedidos físicos programados, preparación y avisos

El cliente elige fecha y hora en el carrito y crea un pedido para pagar físicamente al recogerlo. El pedido comienza `pendiente`, con pago `pendiente`. En una sola transacción se guardan pedido, detalles históricos, reserva de inventario, incremento del cupo, cierre del carrito y aviso persistente. No se escribe en `pago_virtual`.

## Agenda e inventario

Se mantiene `America/Mexico_City`, de lunes a viernes, franjas de diez minutos entre 08:00 y 16:50, hasta la fecha actual más 14 días y antelación estrictamente mayor que diez minutos. El servidor valida de nuevo al confirmar. Las franjas llenas o inactivas no aparecen en las opciones.

Se reutilizan los casos `Crear` y `Actualizar` de franjas, coordinados por `ReservarFranja`. El repositorio admite participar sin commit propio en la transacción del pedido. Un bloqueo asesor de PostgreSQL serializa la ocurrencia fecha/hora incluso antes de existir la fila; el índice único de inicio y la restricción de cupo completan la protección. Cinco solicitudes pueden ocupar una franja: una sexta recibe conflicto y conserva su carrito. Las escrituras CRUD antiguas de franjas quedan bloqueadas para que no se pueda alterar cupo directamente.

La creación reserva unidades: aumenta `stock_reservado` y reduce `stock_disponible`, sin reducir físico. No se admite un nuevo pedido si el disponible actual de algún producto ya está por debajo de su referencia. La igualdad permite pedir, siempre que alcance para la cantidad solicitada. Si precio, cantidades, producto, categoría, umbral o cupo cambiaron, se rechaza y se debe revisar el resumen. Repetir la misma creación con el mismo carrito y fecha devuelve el pedido anterior.

`fecha_programada` guarda el instante elegido. `limite_retiro = fecha_programada + 24 horas` y `limite_prorroga = fecha_programada + 48 horas`: intervalos exactos, sin omitir fines de semana. No se ejecuta ninguna transición automática por esos límites ni se habilitan prórrogas.

## Preparación y entrega

Solo trabajadores y administradores pueden:

1. Marcar cada detalle activo como listo; el botón se sustituye por Producto listo.
2. Marcar el pedido completo como listo cuando todos los detalles estén listos. Se guarda `listo_en`, conservando la fecha y los límites originales.
3. Entregar un pedido listo mediante el diálogo de confirmación, seleccionando efectivo o tarjeta recibidos en tienda.

La entrega confirma pago y pedido como `finalizado`, guarda el método físico y `entregado_en`, resta físico y libera las unidades reservadas en la misma transacción. No descuenta dos veces, no cambia la referencia manual y no crea un pago virtual. El historial registra responsable y momentos de preparación/entrega.

Las ventas directas anteriores del personal siguen entregándose desde el carrito de mostrador. Se distinguen con el nuevo estado `mostrador`, sin fecha programada; ya están pagadas y entregadas. No pasan por preparación pendiente ni consumen una franja.

No se habilitaron cancelar, reembolsar, reprogramar, pagar virtualmente ni cambios automáticos.

## Avisos en vivo y al volver

Redis Pub/Sub distribuye los avisos entre procesos de FastAPI. El navegador del personal mantiene un WebSocket autenticado con la cookie HttpOnly. Se comprueban rol, cuenta activa, expiración y revocación, además del encabezado Origin contra `CORS_ORIGINS`. Las comprobaciones internas del socket no crean peticiones HTTP de verificación de sesión ni renuevan su vencimiento.

- Pedido creado mientras está conectado: HAY UN NUEVO PEDIDO y texto de PEDIDOS amarillo.
- Al entrar o reconectar con avisos pendientes: un solo HAY NUEVOS PEDIDOS.
- Abrir PEDIDOS reconoce los avisos conocidos para ese trabajador y devuelve el texto a blanco.
- Cerrar la banda con X oculta el mensaje, pero no reconoce los avisos ni cambia el amarillo.
- El cursor de lectura es individual y persistente. Otro trabajador conserva sus propios avisos. Abrir Pedidos nunca reconoce eventos posteriores al último recibido por ese navegador.

Redis no guarda el historial de Pub/Sub. Por eso `avisos_pedido` se escribe junto con el pedido y `lecturas_avisos_pedido` conserva el cursor por persona. Los IDs se asignan bajo exclusión de publicación para no saltar commits concurrentes. Una lectura autenticada recupera pendientes al iniciar y el socket se suscribe antes de obtener su instantánea, evitando una ventana de pérdida.

Se publica después del commit. Si Redis falla, el pedido sigue creado y el evento queda pendiente; un proceso de fondo lo reintenta cada segundo. Este proceso consulta la bandeja del servidor: no es sondeo HTTP de sesiones desde el navegador. La entrega de eventos es al menos una vez; el navegador descarta duplicados. Si hay reconexión, recupera el estado persistente y aplica espera incremental entre intentos.

## Interfaz

Pedidos inicia filtrado por pendiente. Se ordena por fecha programada descendente; las ventas sin agenda usan su fecha de creación para el orden. Los filtros de fecha y hora corresponden a la programación en México, no a la creación. Se distinguen colores de estados en tarjetas y selector. Se muestran total y creación dentro de la tarjeta, sin ID en la lista, y Detalles del pedido en amarillo.

El detalle conserva su ID, aumenta texto, colorea estados, muestra fecha programada y oculta fechas de entrega/cancelación inexistentes. Los botones responden al estado real y a todos los detalles listos. Mis pedidos reutiliza la presentación, con datos limitados por el backend al cliente autenticado y sin acciones de personal.

## Instalación y configuración

No cambies las variables de Resend. Con el entorno virtual activo:

```bash
cd Backend
python -m pip install -r requirements.txt
alembic current
alembic upgrade head
```

Dependencias nuevas: `redis==6.4.0` (cliente Redis síncrono y asíncrono) y `websockets>=13,<17` (transporte WebSocket de Uvicorn). React usa la API WebSocket nativa, sin biblioteca adicional.

Redis es un servicio independiente, no basta instalar la biblioteca Python. Por ejemplo, en Ubuntu/WSL:

```bash
sudo apt update
sudo apt install redis-server
sudo service redis-server start
redis-cli ping
```

La última orden debe responder PONG. Configura en `Backend/.env`:

```dotenv
REDIS_URL=redis://127.0.0.1:6379/0
```

En producción usa un servicio Redis accesible por todos los procesos del backend y su URL privada autenticada (`rediss://` cuando el proveedor requiera TLS). Conserva `CORS_ORIGINS` con el origen real del frontend. El proxy de desarrollo de Vite ya admite WebSockets; el proxy de producción debe reenviar el Upgrade de `/api/pedidos-flujo/avisos/ws`, o la ruta equivalente según `VITE_API_URL`. Las conexiones HTTPS usan wss automáticamente. Los mensajes no contienen tokens, correos ni contenido de pedidos.

No se modificó `.env` ni se migró tu base externa. La migración `a95fd87320bc` sigue a `f82ac7069d14`: añade fecha_programada, detalle.listo, estado mostrador y tablas de avisos/lecturas. Recupera fechas de las franjas existentes, identifica ventas directas entregadas y prepara avisos para pedidos pendientes antiguos. El downgrade se detiene si perdería avisos. Para una base con tablas sin Alembic, primero contrasta el esquema; no uses stamp head para saltar cambios pendientes.

## API

| Ruta | Acción |
| --- | --- |
| POST `/pedidos-flujo/cliente` | `{carrito_id, revision, fecha_programada}`; cliente autenticado. |
| POST `/pedidos-flujo/{pedido}/detalles/{detalle}/listo` | Marca un producto como listo; personal. |
| POST `/pedidos-flujo/{pedido}/listo` | Valida que todos los productos estén listos; personal. |
| POST `/pedidos-flujo/{pedido}/entregar` | `{metodo: "efectivo" o "tarjeta"}`; personal. |
| GET `/pedidos-flujo/avisos/estado` | Recupera aviso pendiente y último evento; personal. |
| POST `/pedidos-flujo/avisos/vistos` | `{hasta_evento}`; reconocimiento del trabajador autenticado. |
| WS `/pedidos-flujo/avisos/ws` | Resumen inicial, nuevos avisos y latidos de conexión; personal. |

## Comprobaciones

PostgreSQL aislado: upgrade/downgrade/upgrade, seis clientes concurrentes para cinco cupos, idempotencia, reservas y entrega, límites 24/48h, propiedad/roles, protección del umbral y rollback tras reservar una franja. Redis y FastAPI reales: Pub/Sub y WebSocket, rechazo de cliente/cookie inválida/Origin ajeno, caída de Redis sin perder el pedido y reintento al restaurarlo. Chromium: creación desde carrito, aviso instantáneo amarillo, lectura individual, ausencia y regreso con aviso plural, preparación por producto, pedido listo y entrega con pago físico; pantallas a 390/768/1280 sin desbordamiento ni errores JS. Lint, build y prueba existente de rutas del frontend.
