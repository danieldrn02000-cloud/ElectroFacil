# Avisos y cancelaciones sin sondeo ocioso

## Actualización

Antes de iniciar el backend actualizado, desde `Backend` y con el entorno Python activado:

```bash
alembic upgrade head
```

La migración `f8d20a731b46` añade a `intentos_checkout`:

- `proxima_revision_en`: fecha persistente de la siguiente conciliación.
- `intentos_conciliacion`: contador de consultas de conciliación.
- Un índice por estado y fecha, y triggers que avisan al confirmar cambios de la agenda.

También publica revocaciones de sesiones y cambios de acceso de usuarios. Es necesario aplicar la migración: crear las columnas manualmente no instala esas señales.

No hay nuevas dependencias. Se reutilizan `asyncio`, SQLAlchemy y `psycopg`. `DATABASE_LISTEN_URL`, si se usa, debe apuntar **a la misma base de datos** que `DATABASE_URL`, mediante conexión directa o pooling de sesión. El pooling transaccional no mantiene LISTEN. Cada proceso FastAPI mantiene una conexión dedicada.

## WebSockets

1. Al conectar se suscribe la cola y se autentica la cookie y el rol. Se envía una instantánea: un resumen de los avisos durables pendientes de esa cuenta y su cursor.
2. Cada 15 segundos se envía únicamente `{"tipo":"latido"}`. No abre una sesión SQL, no valida el token ni consulta avisos.
3. Al recibir una señal relevante de PostgreSQL se consulta el resumen correspondiente. Un cliente solo recibe señales de sus pedidos; pedidos y reembolsos conservan canales y cursores separados.
4. Si se pierde LISTEN, se fuerza una reconexión del navegador. Al restablecerlo también se sincroniza: el handshake vuelve a autenticar y la instantánea recupera cambios ocurridos durante la ausencia. Las señales son transitorias; las tablas de avisos son la fuente durable.
5. El frontend no duplica el resumen inicial con una petición HTTP. Usa HTTP como respaldo si el socket falla o no entrega un resumen en cinco segundos. Al cambiar de cuenta se aborta ese respaldo y se cierra el socket.

Los resúmenes acotan los avisos al cursor informado, para que un commit concurrente quede en el siguiente resumen.

## Sesiones sin revisión periódica

La interfaz comprueba la sesión al pulsar botones, enviar formularios y cambiar de pantalla, incluyendo Atrás/Adelante. Las comprobaciones simultáneas comparten la petición en curso. No existe un temporizador de comprobación cada 60 segundos.

Los endpoints protegidos siguen autorizando cada petición. El WebSocket se autentica al conectar; después utiliza el vencimiento ya conocido y señales de PostgreSQL para cerrar sesiones revocadas o cuentas con cambios de rol/estado, sin sondeo SQL. Si se pierde la escucha, se cierra el socket para no conservar una identidad cuya revocación pudiera haberse perdido.

## Cancelaciones de pago

- LISTEN se activa **antes** de recuperar la agenda al arrancar. Cada reconexión despierta el conciliador y recupera cambios perdidos.
- Solo se procesan intentos `cancelando` cuya revisión ya venció, en lotes de hasta 100. Cada operación confirma por separado.
- Si no quedan pendientes, el proceso espera una señal, sin consultas periódicas. Si hay una revisión futura, espera hasta esa fecha; una señal puede adelantar la recuperación de la agenda.
- Cerrar la preferencia inicia el margen de seguridad existente de 60 segundos. La siguiente consulta se programa para ese límite. Una petición manual durante la espera no adelanta la conciliación.
- Los fallos temporales guardan esperas crecientes de 15, 30, 60, 120, 240 y hasta 300 segundos. La fecha y el contador sobreviven a reinicios. Los errores permanentes pasan a `revision`, sin fecha automática; una consulta explícita permite retomarlos después de corregir la causa.
- Un fallo al leer la agenda reintenta la recuperación en 30 segundos. Una base de datos inaccesible no se interpreta como una agenda vacía.
- Se conserva el orden de bloqueo usuario → intento, se vuelve a comprobar la fecha después de bloquear y no se mantiene una transacción abierta mientras el reloj espera. Esto evita que dos procesos consulten sucesivamente el mismo intento antes de su nueva fecha.
- La ausencia de usuarios conectados no detiene las conciliaciones. Un pago aprobado crea o actualiza el pedido; un error o un timeout nunca libera reservas por sí solo.

La [agenda de correos y vencimientos](README-agenda-correos-y-vencimientos.md) también guarda su próxima ejecución y espera señales o fechas. Los vencimientos conservan los minutos múltiplos de diez; sin tareas no se consulta una agenda vacía.

## Verificación

```bash
# Desde Backend
python -m unittest discover -s tests -v

# Desde Frontend/electrofacil-frontend
node --test tests/*.test.js
npm run build
npm run lint
```

Las pruebas locales de persistencia usan SQLite y un proveedor de pagos simulado; no reproducen los bloqueos ni los triggers de PostgreSQL. La migración también puede inspeccionarse sin conectarse a la base de datos con `alembic upgrade f7b329d016ef:head --sql`, usando una URL de PostgreSQL. Para comprobar el despliegue, aplicar la migración en PostgreSQL y verificar que un cambio confirmado de la agenda despierta al trabajador y que un rollback no publica señales.
