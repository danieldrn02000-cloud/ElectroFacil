# Suspensión, baja y cierre de sesiones

El detalle de usuario permite suspender, dar de baja, cerrar todas las sesiones o anular una restricción. Las operaciones se autorizan en el backend con la identidad del administrador. No se elimina la cuenta ni su historial.

## Interfaz

- Usuario activo: Suspender usuario y Dar de baja en rojo intenso; Cerrar sesión del usuario también en rojo. Estado activo en verde.
- Usuario suspendido o de baja: se oculta la columna de acciones y el botón inferior cambia a Anular baja/suspensión en amarillo. Estado suspendido en amarillo y baja en rojo.
- `motivoSuspensionBaja.jsx`: solicita motivo obligatorio, hasta 2000 caracteres. En suspensión muestra un selector de 1 a 30 días. En baja oculta el periodo y muestra un SVG rojo con el aviso permanente. Cancelar vuelve al detalle sin escribir datos ni enviar correo.
- La URL guarda solamente el ID del usuario y el modo de la interfaz. La página funciona al recargar; motivo y periodo no se guardan en localStorage ni se incluyen en la URL.

## Estado y fecha

`usuarios.suspendido_hasta` es PostgreSQL **DATE**, nullable. Se usa el calendario de `America/Mexico_City`. Una suspensión de N días guarda `fecha_actual_de_México + N días` y la fecha guardada es exclusiva: al llegar ese día permite un nuevo inicio de sesión. Se trata de días de calendario, no de intervalos exactos de 24 horas.

El login comprueba las credenciales. Con credenciales correctas:

- `suspendido`, fecha futura: responde 401 con **Inicio de sesión denegado**.
- `suspendido`, fecha alcanzada: cambia el estado a `activo`, limpia `suspendido_hasta` y emite una sesión nueva.
- `suspendido`, sin fecha: mantiene el bloqueo de las suspensiones antiguas; requieren anulación manual.
- `baja`: responde 401 con **Inicio de sesión denegado** sin vencimiento automático.
- `activo`: conserva el inicio de sesión habitual.

Una suspensión vencida también se normaliza antes de solicitar recuperación de contraseña, para que una persona que olvidó su contraseña pueda volver a entrar una vez cumplido el periodo.

Anular suspensión/baja cambia a `activo` y limpia la fecha. No envía correo. Las cookies antiguas siguen revocadas: el usuario debe iniciar una sesión nueva.

## Sesiones y concurrencia

Suspender o dar de baja confirma en una transacción el estado, la fecha, la revocación de **todas** las sesiones del usuario, la invalidación de recuperaciones pendientes y la creación de la notificación administrativa. Si falla la escritura de base de datos, se revierte todo.

Cerrar sesiones revoca todas las del usuario, sin cambiar su estado ni enviar correo. Una cuenta activa puede iniciar sesión nuevamente.

La creación de sesión bloquea y vuelve a leer el usuario, por lo que un login concurrente no puede emitir una sesión válida después de que se haya confirmado una suspensión o baja. La actualización de actividad vuelve a leer las sesiones bloqueadas y nunca borra una revocación concurrente.

React comprueba `GET /sesiones_usuarios/vigencia` cada 15 segundos mientras la pestaña está visible, y al recuperar foco o visibilidad. Un 401 retira la identidad y vuelve a Bienvenida. Una petición protegida también detecta la revocación inmediatamente al ejecutarse. No se añaden spinners ni se consulta por cada cambio de página. La comprobación de vigencia no modifica última actividad ni prolonga el vencimiento; un fallo de red no cierra la sesión.

Las rutas antiguas de baja y edición directa de estado se rechazan para impedir omitir motivo, aviso o revocación. La revocación de sesiones de otro usuario requiere administrador. La ruta antigua de revocación de todas las sesiones delega a la misma operación transaccional.

## Avisos por Resend

La suspensión envía al correo del usuario el periodo, el motivo y el contacto del administrador. La baja explica que no podrá iniciar sesión permanentemente salvo anulación administrativa, e incluye motivo y contacto. `Reply-To` apunta al correo del administrador que decidió la sanción, recuperado de PostgreSQL.

El envío se intenta después de confirmar la decisión. Si el proveedor falla, la cuenta sigue bloqueada y la notificación pasa a `fallido`. El administrador puede reintentar desde Detalles de notificación, hasta un total de cinco intentos. El reintento conserva destinatario, motivo, periodo, contacto y clave de idempotencia del aviso; no crea otro castigo ni lo prolonga. Se rechazan avisos de sanciones anuladas, modificadas o vencidas. El personal sin rol administrador no puede reenviar estos avisos.

Se añade `notificaciones.contexto` (JSON nullable) para conservar estos datos y permitir reintentos. No contiene contraseñas ni códigos y se excluye de las colecciones públicas. La anulación marca como no reenviables los avisos pendientes/fallidos anteriores conservando el historial.

Se mantiene el SDK y las variables de Resend existentes. No hay nuevas dependencias externas.

## Migración

Con el entorno virtual activo y tu base configurada en `Backend/.env`:

```bash
cd Backend
alembic upgrade head
```

Revisión nueva: `d891e3a720f6`, después de `c7e92a8164b0`.

Añade `usuarios.suspendido_hasta`, una restricción que permite fecha solamente para estado suspendido y `notificaciones.contexto`. Los usuarios existentes conservan su estado y reciben fecha NULL. El downgrade se detiene si existen fechas o contextos que se perderían.

La migración se aplicó y verificó en PostgreSQL temporal, incluyendo upgrade/downgrade/upgrade y conservación de estados. Aquí no existe `Backend/.env`, por lo que no se modificó una base externa del proyecto.

## Archivos y API

- `estado_usuario.py` y `moderacion_usuario.py`: reglas de calendario y transiciones.
- `ModerarUsuario`: coordina decisión y aviso mediante puertos.
- `PostgresModeracionRepository`: bloqueos, transacción, sesiones, notificaciones y reintentos.
- `CorreoResend`: implementa el puerto de avisos administrativos además del puerto de códigos existente.
- `administracion_usuarios_router.py`: adaptación HTTP y autorización.
- `useAccionesUsuarios`, `useMotivoSuspensionBaja` y `useVigenciaSesion`: coordinación de acciones, formulario y comprobación de sesión.

| Endpoint | Función |
| --- | --- |
| `POST /administracion/usuarios/{registro}/restriccion` | Recibe `accion` (`suspender` o `baja`), `motivo` y `dias` solamente para suspensión. |
| `POST /administracion/usuarios/{registro}/reactivar` | Anula suspensión/baja, sin correo. |
| `POST /administracion/usuarios/{registro}/cerrar-sesiones` | Revoca las sesiones del usuario, sin cambiar su estado. |
| `GET /sesiones_usuarios/vigencia` | Comprueba la cookie sin registrar actividad artificial. |
| `PATCH /notificaciones/{id}/reintentar` | Mantiene los reintentos de códigos y admite los nuevos avisos administrativos. |

## Comprobaciones

Se probaron API, PostgreSQL aislado y Chromium con correo simulado: permisos, motivo, límites 1–30, fecha de México, denegación, vencimiento, baja, anulación sin correo, cierre de todas las sesiones, recuperación invalidada, fallo/reintento de avisos, rollback ante error SQL y login concurrente con suspensión.

También se comprobaron colores, cancelación, recarga, advertencia SVG, cierre de una pestaña abierta por vigencia/foco y anchos 390/768/1280 sin errores JavaScript ni desbordamiento. Se verificó que una entidad de actividad obsoleta no revive una sesión revocada y que consultar vigencia no cambia última actividad.

Los scripts, claves, cuentas y correos de prueba son temporales. No se enviaron correos reales durante estas comprobaciones.
