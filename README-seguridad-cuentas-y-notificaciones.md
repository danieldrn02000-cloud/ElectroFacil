# Altas verificadas, contraseñas y notificaciones

La misma pantalla `CodigoRegistro` sirve para tres operaciones. El propósito se comprueba en el backend; cambiar el parámetro visual de la URL no permite usar el código de otra operación.

| Operación | Destinatario | Resultado al validar |
| --- | --- | --- |
| Registro público | Correo del nuevo cliente | Crea el cliente e inicia su sesión. |
| Añadir usuario desde administración | Correo del administrador autenticado | Crea el usuario con el rol solicitado y conserva la sesión del administrador. |
| Recuperar contraseña | Correo de la cuenta asociada al registro escrito en el login | Autoriza brevemente a establecer una contraseña; todavía no inicia sesión. |

## Alta administrativa

El formulario recoge registro, nombre, apellidos, correo institucional, contraseña, confirmación y rol. Solo un administrador autenticado puede solicitarla y el correo destinatario procede de su identidad del servidor. El código y la solicitud quedan vinculados a ese administrador; otro administrador no puede confirmarlos.

La contraseña pendiente se conserva como Argon2id. No se crea el usuario hasta validar el código. Se admite cliente, trabajador o administrador; el cliente conserva las validaciones institucionales anteriores. Al terminar se vuelve a Usuarios y no se entra como el usuario recién creado.

El alta directa antigua `POST /usuarios/` queda deshabilitada con 409 para impedir omitir la comprobación. Las modificaciones administrativas de usuarios ya no aceptan `password_hash`: deben utilizar los flujos específicos de contraseña. Los hashes de usuario no se serializan en respuestas HTTP. La creación manual de sesiones por `POST /sesiones_usuarios/` también queda deshabilitada; las sesiones se emiten únicamente mediante autenticación o prueba de correo.

## Cambio de contraseña con sesión abierta

Desde Mi sesión → Cambiar contraseña se abre `CambiarContraseña.jsx`, dentro del marco habitual con toolbar y sidebar. Pide contraseña actual y nueva. La API verifica la actual, protege la nueva con Argon2id y actualiza el usuario en una transacción. Rechaza una nueva contraseña idéntica a la anterior.

Este cambio no envía códigos ni correos. Conserva la sesión que lo realiza, revoca las otras sesiones e invalida recuperaciones pendientes de la misma cuenta. La autoridad procede de la cookie de sesión, nunca de un registro enviado por el formulario.

## Recuperación desde el login

Primero escribe el registro y pulsa ¿Olvidaste tu contraseña? No es necesario escribir la contraseña anterior. Se envía un código al correo guardado en esa cuenta; el navegador no elige el destinatario ni recibe el correo completo.

Al verificar el código, la API crea una autorización aleatoria de un uso, con diez minutos de vigencia, guardada en una cookie HttpOnly. El código ya no puede verificarse de nuevo. Entonces se abre `ReestablecerContraseña.jsx`. La pantalla comprueba esa autorización también al recargar: una URL directa no permite cambiar contraseñas.

Al guardar una contraseña nueva, una transacción actualiza su hash, consume la autorización, invalida las recuperaciones anteriores, revoca las sesiones antiguas y crea una sesión nueva. Solo después la interfaz entra a Principal. La sesión de cliente conserva 30 días de duración y la del personal 8 horas. Si el guardado de la sesión falla, también se revierten la contraseña y el consumo de la autorización.

Las solicitudes de registros desconocidos o inactivos reciben el mensaje genérico de recuperación sin enviar un correo ni insertar una notificación ficticia. Mantienen los mismos límites por registro. Una recuperación pierde validez si la contraseña real cambió después de solicitarla.

## Historial y detalle de notificaciones

El historial se consulta con los permisos de personal existentes. Muestra destinatario fuera de la tarjeta, y dentro último intento, estado y tipo. El filtro de fecha se aplica a `ultimo_intento_en` en la zona horaria del navegador; el filtro de estado permite todos, pendiente, fallido o enviado. Las colecciones se cargan completas antes de aplicar los filtros.

Los estados tienen etiqueta y color: verde para enviado, amarillo para pendiente y rojo para fallido. Ver detalles abre `detalleNotificacion.jsx`, con ruta por ID que también funciona al recargar.

El detalle incluye destinatario, enviado en, estado, intentos, creación, último intento y tipo. Si no hay error, no aparecen ni el apartado Error ni el botón Reintentar envío. Si hay error, el botón respeta el estado fallido y el límite de cinco intentos.

Reintentar ahora efectúa un envío real mediante el puerto de correo. Como el código original solo se guarda como HMAC, el reintento genera uno nuevo e invalida el anterior. Conserva la misma fila de notificación, incrementa sus intentos y actualiza fechas, estado y error. Se crea una nueva clave de idempotencia para que el proveedor no confunda el contenido nuevo con el envío anterior. No se reenvían solicitudes consumidas o ya verificadas; el reintento del alta administrativa queda reservado a su autor. Otros tipos de notificación sin una solicitud de código relacionada se rechazan sin inventar contenido.

## Configuración y migración

Se mantiene el SDK de Resend y las variables existentes:

```dotenv
RESEND_API_KEY=re_tu_clave
RESEND_FROM_EMAIL="ElectroFacil <cuentas@electro-facil.com>"
REGISTRATION_CODE_SECRET=tu_secreto_existente
AUTH_COOKIE_SECURE=false
```

No cambies el secreto existente solo para instalar esta actualización: invalidaría los códigos pendientes. Usa `AUTH_COOKIE_SECURE=true` para las cookies de estos flujos bajo HTTPS. No hay dependencias nuevas.

Con el entorno virtual activo y la base configurada en `Backend/.env`, ejecuta:

```bash
cd Backend
alembic upgrade head
```

La nueva revisión `c7e92a8164b0` sigue a `a6d4b219e730`. Añade propósito, administrador autor y autorización de recuperación a `registros_pendientes`, y sustituye la unicidad global del registro/correo por registro y propósito. Los códigos públicos anteriores conservan `registro` como propósito predeterminado. No borra usuarios ni notificaciones.

El downgrade se detiene si existen solicitudes de los nuevos propósitos, para no descartar autorizaciones ni datos automáticamente. En este entorno se ejecutó upgrade/downgrade/upgrade en PostgreSQL aislado, sin modificar una base externa del proyecto.

## API y separación de responsabilidades

- `/cuenta/alta/solicitar`, `/pendiente`, `/reenviar`, `/confirmar`: altas administrativas, con sesión y autoría verificadas.
- `/cuenta/recuperacion/solicitar`, `/pendiente`, `/reenviar`, `/verificar`: solicitud y prueba del correo.
- `/cuenta/recuperacion/autorizacion`, `/restablecer`: autorización breve y modificación atómica.
- `DELETE /cuenta/recuperacion`: elimina las cookies del flujo al cancelar.
- `PATCH /cuenta/password`: cambio autenticado con contraseña actual.
- `PATCH /notificaciones/{id}/reintentar`: genera y envía un código nuevo para la solicitud relacionada.

`GestionarCuenta` coordina puertos, sin depender de SQLAlchemy ni del SDK. `PostgresCuentaRepository` implementa bloqueos y transacciones; reutiliza la persistencia de solicitudes y notificaciones del registro. `CorreoResend` adapta el SDK y distingue el asunto/instrucciones según el propósito. Los hooks de React coordinan estado y transporte; las páginas presentan los formularios.

Se mantienen los límites del código: diez minutos, 60 segundos entre envíos, cinco envíos por hora y cinco intentos incorrectos antes de un bloqueo de diez minutos. Reenviar no borra los intentos de un código todavía vigente.

## Comprobaciones realizadas

API y PostgreSQL aislados: altas con los tres roles, destinatario y autoría, separación de propósitos, bloqueo por intentos, vencimiento, cambio sin correo, recuperación de un uso, revocación de sesiones, reintentos de notificaciones y compatibilidad del registro público. Se comprobaron confirmaciones simultáneas y se forzó un fallo al guardar la sesión para verificar la reversión completa de la contraseña y autorización.

Chromium: alta administrativa → código → usuarios; Mi sesión → cambio de contraseña; login → código → recuperación → Principal; filtros, colores y detalles de notificaciones, incluido el reintento y la desaparición de error/botón después del éxito. Se comprobaron recargas, anchos 390/768/1280 y ausencia de errores JavaScript o desbordamiento horizontal.

Los correos se sustituyeron por un adaptador temporal y no se enviaron mensajes reales ni se modificó una base externa. Las credenciales, códigos y scripts temporales no se incluyen en el repositorio. La validación estática incluye `npm run lint`, `npm run build`, las pruebas de rutas existentes con Node y la importación de FastAPI.
