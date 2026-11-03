# Registro con verificación de correo

Al pulsar **Registrarse**, el backend valida los datos institucionales y guarda una solicitud pendiente. Envía un código de seis dígitos mediante el SDK oficial de Resend y React abre `/CodigoRegistro`, con la ilustración del relé y la distribución de la referencia. El usuario todavía no existe en `usuarios`.

Al validar el código, una sola transacción crea el cliente, abre su sesión de 30 días, consume el código y vincula sus notificaciones. Después React entra a Principal. Una validación repetida o simultánea no crea otra cuenta ni otra sesión.

## Crear y verificar el dominio en Resend

1. Necesitas un dominio propio cuyo DNS puedas administrar. Si no tienes uno, regístralo con un proveedor de dominios. Resend verifica el dominio; no lo compra ni lo registra por ti. No puedes usar `ceti.mx` como remitente sin permiso para administrar su DNS. Los destinatarios de ElectroFacil siguen siendo los alumnos con correo `@ceti.mx`.
2. Crea una cuenta en [Resend](https://resend.com/) y abre **Domains → Add Domain**. Introduce tu dominio o un subdominio destinado a correo, por ejemplo `correo.tu-dominio.com`.
3. En el panel DNS de tu proveedor añade exactamente los registros que muestre Resend para ese dominio: DKIM y los registros SPF/MX correspondientes al envío. Copia los nombres, valores y prioridades del panel; no uses valores de ejemplo ni sustituyas los MX de tu correo existente. Si tu proveedor ofrece proxy DNS, estos registros deben resolver como DNS, sin proxy.
4. Vuelve a Resend, pulsa **Verify DNS Records** y espera a que aparezca **Verified**. La propagación puede tardar. Puedes consultar la [guía de dominios](https://resend.com/docs/dashboard/domains/introduction).
5. En **API Keys**, crea una clave con permiso de envío para ese dominio y guárdala solo en el backend. El remitente debe pertenecer al dominio verificado: si verificaste `correo.tu-dominio.com`, puedes usar `cuentas@correo.tu-dominio.com`. No necesitas crear un buzón para enviar; sí lo necesitas si quieres recibir respuestas en esa dirección.

El remitente de pruebas `onboarding@resend.dev` solo permite enviar al correo asociado a tu cuenta de Resend. No habilita envíos a cualquier alumno. Para probar el flujo completo con correos institucionales, verifica tu propio dominio.

## Configuración y migración

Con tu entorno virtual activo, instala las dependencias desde la raíz del proyecto:

```bash
python -m pip install -r Backend/requirements.txt
```

Configura `Backend/.env` conservando tu `DATABASE_URL` y las demás variables existentes:

```dotenv
RESEND_API_KEY=re_tu_clave
RESEND_FROM_EMAIL="ElectroFacil <cuentas@correo.tu-dominio.com>"
REGISTRATION_CODE_SECRET=tu_secreto_aleatorio
AUTH_COOKIE_SECURE=false
```

Genera el secreto una sola vez y copia su resultado a `REGISTRATION_CODE_SECRET`:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Debe tener al menos 32 caracteres y mantenerse estable entre reinicios. Cambiarlo invalida los códigos pendientes. Nunca uses variables `VITE_` para estas claves ni subas `.env` al repositorio. En desarrollo local con HTTP usa `AUTH_COOKIE_SECURE=false`; para las cookies de este flujo bajo HTTPS usa `true`.

Aplica la migración sobre la base configurada en `Backend/.env`:

```bash
cd Backend
alembic upgrade head
```

La revisión `a6d4b219e730`, posterior a `f1a8c394b620`, crea `registros_pendientes` y permite `notificaciones.usuario_registro = NULL`. Es necesario porque se envía el código antes de crear el usuario. Al confirmar, todas las notificaciones de esa solicitud se vinculan al nuevo cliente. La migración no borra usuarios ni notificaciones existentes. El downgrade se detiene si quedan notificaciones sin usuario, para no descartarlas automáticamente.

Reinicia el backend y el frontend con sus comandos habituales. En este entorno no existe `Backend/.env`: la migración se ejecutó y comprobó en PostgreSQL aislado, sin modificar una base externa del proyecto.

## Reglas del flujo

- Código válido durante 10 minutos y de un solo uso, incluidos ceros iniciales.
- Reenvío tras 60 segundos, hasta cinco envíos por hora y solicitud. Reenviar invalida el código anterior.
- Cinco intentos erróneos bloquean la verificación durante 10 minutos. Reenviar no reinicia los intentos de un código que aún está vigente.
- Contraseña pendiente protegida con Argon2id; código guardado como HMAC-SHA256 con secreto del servidor. No se almacena el código en texto plano ni en las notificaciones.
- La cookie `registro_pendiente` es HttpOnly, dura una hora y permite recargar la pantalla. El navegador no guarda la contraseña ni el código esperado en localStorage o en la URL.
- Cada envío/reenvío crea una notificación `verificacion_registro`, con destinatario, clave de evento, fechas, intentos y estado `pendiente`, `enviado` o `fallido`. `enviado` significa que Resend aceptó el mensaje; no certifica su entrega al buzón.
- Si el proveedor falla, la pantalla muestra el error y permite reenviar cuando termine la espera. No se crea el usuario. Si falta el secreto del servidor, la API responde 503 antes de iniciar la solicitud.
- El alta administrativa también requiere verificar un código enviado al administrador autenticado; el antiguo `POST /usuarios/` ya no crea cuentas directamente. Consulta [los flujos de seguridad de cuenta](README-seguridad-cuentas-y-notificaciones.md).

## Archivos y responsabilidades

La herramienta nueva es **resend**, el SDK oficial de Python, fijado en `Backend/requirements.txt`. Se usa únicamente en el adaptador `correo_resend.py`; el dominio y el caso de uso dependen del puerto `CorreoRegistro`, lo que permite comprobar el flujo sin enviar mensajes reales. `secrets` y `hmac` pertenecen a la biblioteca estándar de Python.

- `RegistroPendiente`: reglas de vencimiento, límites e intentos.
- `VerificarRegistro`: coordina validación, hash de contraseña, generación de código, correo y confirmación.
- `PostgresRegistroRepository`: bloqueos de fila, persistencia de intentos y transacción del alta.
- `registro_request.py` y `registro_router.py`: DTO de entrada y adaptación HTTP/cookies.
- `useCodigoRegistro.js`: estado del formulario, recuperación y reenvío.
- `CodigoRegistro.jsx` y `codigo-registro.css`: diseño de la nueva pantalla; sus estilos están limitados a ella.

La API incorpora `POST /registro/solicitar`, `GET /registro/pendiente`, `POST /registro/reenviar` y `POST /registro/confirmar`. En desarrollo React accede por el proxy `/api`. La confirmación recibe `{"codigo":"123456"}` y la cookie pendiente, y devuelve únicamente identidad pública y vencimiento; la sesión viaja en una cookie HttpOnly.

## Verificación realizada

Se comprobaron upgrade/downgrade de la nueva migración, API con PostgreSQL aislado, consumo simultáneo del código y recorrido real con Chromium: registro → código → Principal, recarga, código inválido, espera para reenvío y anchos móviles. También se forzó un fallo al insertar la sesión para comprobar que se revierten usuario, consumo y vínculo de notificaciones, y que el código sigue permitiendo reintentar. El downgrade con notificaciones sin usuario conserva los datos y se detiene. `npm run lint` y `npm run build` pasan.

El correo se sustituyó por un adaptador temporal de prueba y se comprobó la llamada al SDK sin conexión externa; falta comprobar la entrega real después de configurar el dominio y las credenciales de Resend. Los scripts de prueba y sus códigos no forman parte del repositorio.
