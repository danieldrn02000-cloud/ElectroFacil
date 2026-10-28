# Inicio de sesión en localhost y en otro equipo

## Causa del problema

Abrir el frontend en `http://localhost:5173` mientras `VITE_API_URL` apunta a
`http://127.0.0.1:8000` hace que el navegador llame al backend en otro sitio.
`localhost` y `127.0.0.1` no son el mismo host para las cookies, aunque dirijan a
la misma computadora. Con la cookie `SameSite=Lax`, las peticiones fetch entre
esos sitios no pueden utilizar la cookie como en una petición al mismo sitio.
También puede impedirse que el navegador acepte esa cookie en la respuesta.

El login puede devolver 200 y crear el registro en PostgreSQL, pero categorías
recibe una petición sin cookie y devuelve 401. El frontend interpreta ese 401
como una sesión perdida y vuelve a Bienvenida. `credentials: "include"` no omite
las restricciones SameSite del navegador.

## Corrección

En desarrollo, `clienteHttp.js` usa siempre `/api`. Vite reenvía esas peticiones
al backend y elimina el prefijo `/api`. El navegador recibe la cookie desde el
mismo host en el que abrió el frontend, ya sea localhost, 127.0.0.1 o una IP LAN.

Ejemplo local:

```text
Navegador -> http://localhost:5173/api/categorias/
Vite      -> http://127.0.0.1:8000/categorias/
```

Ejemplo desde el segundo equipo:

```text
Navegador -> http://IP_DEL_EQUIPO_SERVIDOR:5173/api/categorias/
Vite      -> http://127.0.0.1:8000/categorias/
```

La segunda dirección la usa el proceso de Vite en el equipo servidor, no el
navegador del visitante. El backend conserva su cookie HttpOnly y SameSite=Lax;
el token no pasa a localStorage ni a JavaScript.

## Configuración y pasos

En `.env.local` del frontend, la configuración recomendada es:

```dotenv
API_PROXY_TARGET=http://127.0.0.1:8000
```

Si conservas `VITE_API_URL=http://127.0.0.1:8000`, Vite la admite como destino
anterior del proxy cuando no existe `API_PROXY_TARGET`. La URL del navegador
sigue siendo `/api`. Si ambas existen, `API_PROXY_TARGET` tiene prioridad para
el proxy de desarrollo. Sin ninguna, se utiliza `http://127.0.0.1:8000`.

1. Reinicia Vite después de cambiar los archivos o las variables de entorno.
2. Inicia sesión de nuevo en el host que utilices.
3. En la pestaña Red de F12, confirma que login y categorías usan el host del
   frontend y el prefijo `/api`, y que categorías responde 200.

Para acceder desde otro equipo, inicia Vite con `npm run dev -- --host 0.0.0.0`
y abre su IP LAN y puerto. No se comparte la misma cookie entre localhost y
127.0.0.1: cada host mantiene la suya y requiere su propio login.

En producción se mantiene `VITE_API_URL` o `/api` como antes. El proxy de Vite
solo funciona en desarrollo; el despliegue necesita su proxy o una configuración
de orígenes y cookies adecuada. No se modificó la autenticación del backend.

## Concepto utilizado y comprobación

`loadEnv` es una función de Vite que permite leer las variables del modo actual
al preparar su configuración. `API_PROXY_TARGET` se usa en el servidor de
desarrollo y no necesita el prefijo `VITE_`, que corresponde a valores expuestos
al código del navegador. No se instalan bibliotecas.

La reproducción en Chromium utilizó un backend de diagnóstico aislado que emitía
la misma clase de cookie: antes, localhost -> 127.0.0.1 daba login 200 y consulta
401; ambos en 127.0.0.1 daban 200. Después de la corrección se comprobó el flujo
real del frontend a través del proxy en localhost, 127.0.0.1 e IP LAN, con
restauración al recargar y sin errores JavaScript. No se utilizó la base del usuario.
