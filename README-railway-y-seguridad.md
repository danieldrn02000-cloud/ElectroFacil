# Despliegue de ElectroFacil en Railway

Esta configuración empaqueta React y FastAPI en un servicio de Railway, con PostgreSQL como servicio separado. La web se abre en `/`, la API en `/api` y el webhook en `/api/checkout/webhook`. Comparten dominio, por lo que las cookies `Secure`, `HttpOnly` y `SameSite=Lax` funcionan sin depender de cookies entre sitios distintos.

## Cambios de seguridad de esta entrega

- Se dejaron de publicar los CRUD históricos de usuarios, carritos, artículos del carrito, inventario, franjas, pedidos, detalles, historial, pagos virtuales, eventos de pago y reembolsos. Las operaciones actuales usan `/lecturas`, `/mi-carrito`, `/inventario`, `/pedidos-flujo`, `/checkout`, `/mis-reembolsos`, `/reembolsos-personal` y `/administracion/usuarios`.
- Sesiones conserva únicamente iniciar, consultar mi sesión y cerrar mi sesión. Informes conserva el informe semanal; notificaciones conserva el reintento autorizado. Catálogo conserva las operaciones que usa la interfaz y la lista de categorías. Los módulos internos anteriores no se incluyen como routers en la aplicación.
- Todas las cookies de autenticación, registro y recuperación se crean y eliminan con `Secure=True`. La variable antigua `AUTH_COOKIE_SECURE` ya no desactiva esa protección.
- Antes de ejecutar POST, PUT, PATCH o DELETE, se exige un único `Origin` válido y presente en `CORS_ORIGINS`. Si falta, es `null` o pertenece a otro sitio, se responde 403 antes de ejecutar la operación. GET, HEAD y OPTIONS conservan su tratamiento actual. No se confía en Host, Referer ni X-Forwarded-Host para autorizar escrituras.
- Solo POST `/checkout/webhook` está exento de Origin: mantiene obligatoriamente su firma de Mercado Pago y la consulta privada del pago. La excepción también funciona al montar la API en `/api`.

Las otras mejoras de seguridad propuestas quedan pendientes, conforme a lo solicitado.

## 1. Crear el servicio y la base de datos

1. En Railway, crea un proyecto y añade PostgreSQL si no vas a seguir utilizando tu base existente.
2. Conecta el repositorio de ElectroFacil. Mantén la raíz del servicio en la raíz del repositorio, donde están `Dockerfile` y `railway.toml`; no en `Backend` ni en `Frontend`.
3. El Dockerfile compila React con Node 22 y ejecuta FastAPI con Python 3.12. El puerto lo proporciona Railway mediante `PORT`. `railway.toml` ejecuta `alembic upgrade head` como predeploy y utiliza `/health` para verificar que el proceso responde, sin consultar la BD en cada comprobación de salud.
4. Conserva una réplica y un worker, tal como está configurado. Desactiva Serverless/App Sleeping: las agendas de correos y vencimientos deben seguir ejecutándose aunque nadie tenga abierta la aplicación.
5. Genera un dominio público de Railway y después añade tu dominio propio en la configuración de Networking, siguiendo los registros DNS indicados por Railway.

El contenedor confía en los encabezados de proxy para reconocer HTTPS detrás del ingreso de Railway. Se ha preparado para operar detrás de ese proxy administrado, no para exponer Uvicorn directamente a Internet sin él.

## 2. Variables del servicio

Configura estas variables en Railway; no subas un `.env` con credenciales:

| Variable | Valor |
| --- | --- |
| `DATABASE_URL` | Referencia a la URL privada del servicio PostgreSQL, por ejemplo `${{Postgres.DATABASE_URL}}`, adaptando el nombre del servicio. También puede ser tu conexión PostgreSQL existente. |
| `CORS_ORIGINS` | Origen HTTPS exacto desde donde abrirás la web, p. ej. `https://electrofacil.tudominio.mx`. Si utilizas dos dominios, sepáralos con coma y sin rutas ni comodines. |
| `REGISTRATION_CODE_SECRET` | Secreto estable de al menos 32 caracteres. Si migras una BD existente, conserva el secreto actual para poder recuperar los códigos ya cifrados. |
| `RESEND_API_KEY` | Clave privada de Resend. |
| `RESEND_FROM_EMAIL` | Remitente de tu dominio verificado en Resend. |
| `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, `CLOUDINARY_API_SECRET` | Credenciales privadas del almacenamiento de imágenes. |
| `CLOUDINARY_FOLDER` | Opcional, `electrofacil` por defecto. Conserva la carpeta que ya utilizas. |
| `MP_ACCESS_TOKEN` | Credencial privada del vendedor y del entorno que corresponda. |
| `MP_COLLECTOR_ID` | Identificador numérico del vendedor receptor. |
| `MP_WEBHOOK_SECRET` | Firma secreta de la configuración de Webhooks. |
| `MP_TEST_MODE` | `true` para exigir pagos de prueba; `false` cuando utilices pagos reales. |
| `MP_FRONTEND_URL` | URL pública HTTPS de la web, sin `/api`, p. ej. `https://electrofacil.tudominio.mx`. |
| `MP_WEBHOOK_URL` | `https://electrofacil.tudominio.mx/api/checkout/webhook`. Actualiza también la URL de Webhooks en Mercado Pago. |
| `VITE_MP_PUBLIC_KEY` | Clave **pública** del mismo vendedor/aplicación y entorno; se utiliza durante la compilación del frontend. |

Railway proporciona las variables del servicio como argumentos de compilación; el Dockerfile declara `ARG VITE_MP_PUBLIC_KEY`. Al cambiarla debes reconstruir/desplegar de nuevo. Las demás claves privadas no se incorporan al frontend. `VITE_API_URL` queda fijado en `/api` dentro de esta imagen.

`DATABASE_URL` acepta `postgres://`, `postgresql://` o `postgresql+psycopg://`: se normaliza al controlador psycopg 3 instalado, también para Alembic. Se conservan los parámetros de conexión, como `sslmode`. Con PostgreSQL externo usa su configuración SSL requerida. Si usas Neon y una URL agrupada para consultas, configura además `DATABASE_LISTEN_URL` con la conexión **directa** para LISTEN/NOTIFY.

## 3. Datos y archivos persistentes

- Las nuevas fotos, iconos y fichas técnicas PDF se guardan en Cloudinary. El paso para habilitar la entrega de PDF está en [la guía de Cloudinary](README-cloudinary-y-ayuda-pagos.md).
- Los archivos locales anteriores a Cloudinary se sirven desde `Backend/media` (en el contenedor, `/app/media`). Si tienes alguno, conserva el volumen de Railway montado en `/app/media` y copia allí los archivos que quieras mantener accesibles.
- Para conservar cuentas, pedidos y demás datos actuales, traslada la BD existente a PostgreSQL o conecta la actual; crear una base vacía no copia tus datos. No se crean administradores ni contraseñas predeterminadas automáticamente.
- Se verificó la cadena completa de migraciones desde una BD PostgreSQL vacía. Se corrigió la conversión booleana del estado de usuario en una revisión antigua. Esa corrección no vuelve a ejecutar una revisión ya aplicada en tu BD actual.

## 4. Comprobación tras desplegar

1. Abre `https://TU-DOMINIO/health`: debe responder `{"estado":"ok"}`. Esta es una prueba del proceso, no una garantía de conexión a la BD o a los proveedores.
2. Abre la web e inicia sesión. Confirma que la cookie `sesion` tenga Secure y HttpOnly y que se conserve al recargar.
3. Comprueba catálogo, carrito, pedidos y WebSockets. Revisa los logs: la escucha PostgreSQL debe conectar y las agendas deben recuperar tareas pendientes.
4. Realiza una compra de prueba y verifica tanto el retorno a la web como la recepción del webhook firmado. Antes de cobrar de verdad, alinea las credenciales, `MP_COLLECTOR_ID`, `MP_TEST_MODE` y la Public Key del mismo entorno.
5. Prueba la subida de una imagen y un PDF, y un correo con tus credenciales. La validación local de este commit utiliza proveedores simulados; no realiza cargos ni envíos reales.

## Desarrollo y herramientas manuales

Para trabajar solo con la API se conserva `uvicorn app.main:app --reload` desde `Backend`. En producción se utiliza `app.railway:app`, que sirve también la compilación de React.

Las cookies seguras requieren HTTPS; para pruebas desde una IP de la red local utiliza un túnel HTTPS o un servidor local con HTTPS. Añade el origen exacto del frontend/túnel a `CORS_ORIGINS` y reinicia FastAPI. Si haces escrituras con Swagger, curl o Postman, envía también `Origin` con un valor permitido; el webhook no necesita ese encabezado. La protección de origen complementa la sesión y los permisos, no los sustituye.

Para construir manualmente desde la raíz:

```sh
docker build --build-arg VITE_MP_PUBLIC_KEY=TU_CLAVE_PUBLICA -t electrofacil .
```
