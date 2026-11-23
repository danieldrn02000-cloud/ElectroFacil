# Pedidos programados, LISTEN/NOTIFY y vencimientos

Los pedidos físicos del cliente reservan inventario y un cupo de recolección; empiezan pendientes. El personal prepara productos, marca el pedido como listo y confirma pago físico y entrega. Las ventas directas entregadas conservan el estado mostrador, sin agenda. No se habilitan pagos virtuales ni devoluciones de dinero.

## Transporte PostgreSQL y actualización de pantallas

Redis se sustituyó completamente por PostgreSQL LISTEN/NOTIFY. No se necesita otro servidor, Ubuntu ni otra biblioteca Python. `psycopg` y `websockets` ya estaban en requirements. Se eliminó `redis_pedidos.py` y la dependencia `redis`.

`postgres_notificaciones.py` ejecuta `pg_notify` parametrizado dentro de la misma transacción que modifica el pedido. PostgreSQL entrega la señal al hacer commit y la descarta si hay rollback. La creación emite tipo nuevo; preparación, entrega, venta directa y vencimientos emiten actualizado.

`postgres_pedidos.py` mantiene una conexión de escucha dedicada por proceso de FastAPI, con autocommit, y distribuye las señales a las colas de sus WebSockets. Las colas están acotadas: si un consumidor queda rezagado recibe una instrucción de sincronización completa. Los mensajes no contienen credenciales, correos ni detalles de pedidos.

Al iniciar o restablecer LISTEN se solicita una sincronización de los navegadores conectados, porque las señales emitidas durante una desconexión no se conservan. Las tablas `avisos_pedido` y `lecturas_avisos_pedido` siguen siendo la fuente durable de avisos y reconocimiento individual del trabajador. Cerrar la banda no reconoce avisos; abrir PEDIDOS sí. Se mantienen el aviso singular en vivo, el plural al volver y el amarillo hasta reconocerlos.

El frontend incrementa su revisión también para cambios de estado y sincronizaciones, aunque no haya un nuevo ID de aviso. `useDatosPagina` vuelve a consultar las colecciones de Pedidos y detalle/finalización conservando la pantalla y sus filtros. Un empleado que está mirando la lista ve aparecer pedidos y cambios de estado sin recargar.

Las acciones de preparación del personal actualizan los datos del pedido en segundo plano, sin invalidar el detalle ni volver a cargar las categorías. El botón pulsado muestra spinner y **Marcando como listo** hasta completar la escritura y la lectura actualizada. Las consultas se coordinan con WebSocket para que una respuesta antigua no sustituya otra más reciente. Si falla la actualización, se conserva la vista y se ofrece reintentar solo la lectura; la carga inicial mantiene su skeleton y tratamiento de errores.

Los avisos generales, de pedidos, existencias e intentos y los mensajes de error comparten la subida inicial de dos segundos de las pantallas de inicio. Un aviso nuevo reinicia la animación incluso cuando repite el texto; un simple cambio de datos no la reinicia. Se respeta la preferencia de movimiento reducido. En Principal, las categorías crecen con el documento y se recorren con la rueda, sin un área de desplazamiento interior; las demás listas mantienen su comportamiento.

El socket continúa autenticándose con cookie HttpOnly y validando rol, cuenta, revocación, expiración y Origin. Sus latidos no ejecutan consultas SQL. La sesión se autentica al conectar y en las peticiones protegidas; las revocaciones llegan por eventos. La interfaz la comprueba al usar botones y cambiar de pantalla, sin temporizador de 60 segundos. Véase [avisos y cancelaciones sin sondeo](README-avisos-y-cancelaciones-sin-sondeo.md).

## Revisión automática de plazos

Al arrancar el servidor se revisa inmediatamente la última franja de diez minutos, utilizando su fecha y hora como corte: 11:03→11:00, 11:33→11:30. Así se recuperan los vencimientos ocurridos durante una caída sin adelantar los que aún no correspondían a esa franja. Después se espera al límite exacto correspondiente al próximo vencimiento, sin consultar franjas vacías (ver [la agenda persistente](README-agenda-correos-y-vencimientos.md)): hh:00, hh:10, hh:20, hh:30, hh:40 y hh:50. Si el equipo se reanuda tarde a las 11:13, espera a las 11:20. Se necesita mantener el backend en ejecución; no se depende de un navegador abierto.

Se conserva el comportamiento actual del proyecto: los límites se establecen al marcar listo, a 24 y 48 horas desde la fecha programada o la preparación, lo que ocurra después. Los pedidos sin límites establecidos todavía no vencen automáticamente. Preparar durante una prórroga ya iniciada no reinicia los plazos. Son horas exactas, sin omitir fines de semana.

| Condición | Resultado |
| --- | --- |
| Antes del límite de retiro | Conserva su estado. |
| Se alcanzó retiro, aún no prórroga | Pendiente/listo pasan a prorroga. |
| Se alcanzó prórroga y no está pagado | Pedido cancelado. |
| Se alcanzó prórroga y estaba pagado | Pedido cancelado y pago reembolso pendiente; interfaz muestra espera de reembolso. |
| Ya entregado, cancelado o venta mostrador | No se modifica. |

Si ambos límites vencieron durante una caída, se cancela directamente. No se procesa un reembolso: solo se deja la marca pendiente para el módulo correspondiente.

La cancelación libera las reservas, recalcula disponible y libera el cupo, sin alterar el stock físico ni la referencia manual. Se registra movimiento e historial con actor Sistema. Cada pedido confirma por separado, bajo bloqueo de pedido, productos por ID y franja. La comprobación del estado después del bloqueo y las claves únicas evitan duplicar efectos aunque haya varios procesos revisando. Si las reservas o el cupo son inconsistentes, se revierte ese pedido y se registra su ID para revisión; los demás pueden continuar.

Durante prórroga el personal todavía puede preparar los productos y entregar antes del límite final. Marcarlo listo no elimina la prórroga ni reinicia los plazos. La API rechaza entregar después del límite final aunque todavía no haya llegado el siguiente ciclo del temporizador.

## Pantallas

Después de crear el pedido, el cliente navega a PedidoRealizado con el ID del pedido. La página muestra éxito, fecha programada, instrucciones de recolección y accesos a detalle, QR y principal. El texto conserva los plazos reales de 24/48 horas y los avisos en el sitio.

Entregar pedido en el detalle del personal navega a FinalizarPedido. Después de elegir el pago físico recibido, se exige identificar al cliente mediante QR, código de seis dígitos o contraseña del propietario. Una validación correcta registra la entrega y vuelve al detalle actualizado. No hay un botón que omita la identificación. Instalación, migración y validación se describen en `README-recoleccion-qr.md`.

Pedidos conserva filtros y orden por agenda descendente, pendiente predeterminado, estados coloreados y detalles amarillos. Se añade el filtro Espera de reembolso mediante el estado de pago reembolso pendiente.

## Instalación y arranque, incluido Windows

Con el entorno virtual activo, desde Backend:

```powershell
python -m pip install -r requirements.txt
alembic current
alembic upgrade head
python -m uvicorn app.main:app --reload --loop app.infrastructure.bucle_asyncio:crear_bucle
```

El comando de arranque usa SelectorEventLoop, compatible con psycopg asíncrono en Windows. También sirve en Linux. No hace falta instalar WSL, Redis ni una extensión de PostgreSQL.

Se conserva `DATABASE_URL`. Si usabas REDIS_URL, ya no se consulta y puedes retirarla de tu .env; el archivo local no fue modificado. Quitar Redis de requirements no desinstala automáticamente el paquete de un entorno existente; opcionalmente puedes ejecutar `python -m pip uninstall redis`.

LISTEN necesita una conexión PostgreSQL directa o con pooling en modo sesión, no un pool en modo transacción. Si la aplicación usa un pool transaccional, configura opcionalmente `DATABASE_LISTEN_URL` con la conexión directa o de sesión para la escucha. Si no está definida, se utiliza DATABASE_URL. Se consume una conexión dedicada adicional por proceso.

`CORS_ORIGINS` debe incluir el origen real del frontend. Vite ya permite el Upgrade WebSocket; el proxy de producción también debe reenviarlo. HTTPS utiliza wss. La tarea de revisión debe vivir en un proceso de backend persistente; un alojamiento que se suspende no puede ejecutar revisiones mientras está detenido.

## Migración

Revisión `b62e709ac815`, posterior a `a95fd87320bc`:

- Elimina el indicador publicado, exclusivo del transporte Redis; conserva avisos e identificadores de lectura.
- Permite actor NULL en historial para acciones del sistema, sin atribuirlas a un empleado.
- Añade índice parcial de límites para pedidos activos.

Se verificó upgrade/downgrade/upgrade en PostgreSQL aislado. El downgrade se detiene si hay eventos automáticos que requieren actor NULL. No se aplicó a tu base externa ni se cambió .env. Si tu base tiene tablas pero no usa Alembic, primero contrasta el esquema antes de elegir una revisión inicial.

## Validación

PostgreSQL y FastAPI locales sin Redis: avisos WebSocket reales, NOTIFY visible solo tras commit y ausente tras rollback, dos escuchas independientes, corte real de la conexión LISTEN y recuperación de cambios en una lista abierta. Vencimientos con reloj inyectado: antes e igualdad de 24/48 horas, prórroga entregable, cancelación pagada y no pagada, conservación de ventas entregadas, reservas/cupo, dos revisores simultáneos y rollback de liberación ante fallo de historial.

Chromium: creación redirige a confirmación, lista abierta recibe pedidos y cambios de estado sin navegación, entrega navega a finalización, identificación pendiente deshabilitada, confirmación manual y vuelta al detalle. Pantallas a 390/768/1280 sin errores JS ni desbordamiento. Lint, build y prueba existente de rutas.

## Avisos de pedido listo para el cliente

Al marcar el pedido completo como listo se guarda un registro en `avisos_pedido_listo`, asociado al cliente, dentro de la misma transacción. Cada nueva preparación tras reprogramar genera otro aviso. El canal incluye el propietario y los sockets de cliente descartan eventos de otras cuentas. El personal conserva sus avisos independientes.

El cliente recibe **TU PEDIDO ESTA LISTO!**, se actualiza su interfaz y **Mis pedidos** se resalta en naranja. Si estaba fuera del sitio, recupera el aviso no visto al volver. Cerrar la banda solo oculta el mensaje; pulsar Mis pedidos reconoce los avisos recibidos y retira el resaltado. Los posteriores no se reconocen por accidente. Pedidos entregados o cancelados dejan de avisar.

Rutas propias del cliente, con sesión y comprobación de rol/propiedad:

- GET `/pedidos-flujo/mis-avisos/estado`.
- POST `/pedidos-flujo/mis-avisos/vistos`, con `{hasta_evento}`.
- WS `/pedidos-flujo/mis-avisos/ws`.

Nueva revisión **c83d920ea614**, posterior a b62e709ac815: crea tabla e índice y recupera avisos para pedidos programados ya listos y no entregados/cancelados. No envía correos ni modifica pagos. El downgrade se detiene si perdería avisos o lecturas. Ejecuta `alembic upgrade head` sobre una base ya gestionada por Alembic; no se migró tu base externa ni se modificó .env.

Se probaron migraciones de ida y vuelta sin datos, reloj controlado con recuperación inicial 11:03→revisión 11:00→11:10→11:20 y reanudación tardía 11:13→11:20; aviso en vivo y al volver en Chromium, actualización de Mis pedidos, color de toolbar, lectura persistente, cierre sin reconocer, aislamiento entre clientes, permisos HTTP/WebSocket y supresión del aviso tras entregar. Sin errores JS ni desbordamiento a 390/768/1280.

## Cancelación y reprogramación manuales

Se añadieron avisos durables de cancelación y reprogramación y una cola visual FIFO compartida con los avisos de operaciones: X avanza al siguiente sin superponer bandas. La revisión **f29c01ad673e** conserva IDs y cursores y permite avisar otra vez al cliente si el pedido reprogramado vuelve a estar listo. Reglas, migración y validación en [Cancelación, reprogramación y roles](README-cancelacion-reprogramacion-y-roles.md).
