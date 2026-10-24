# Intentos de inicio de sesión y perfil autenticado

## Instrucciones del proyecto

Se leyeron las reglas de `.agents/skills/Skill para desarrollar ElectroFacil.md`.
Se conserva la arquitectura hexagonal, la separación de responsabilidades y
los comentarios existentes. No se añadieron dependencias ni se crearon commits.

## Bloqueo visual tras diez fallos

- Solo las respuestas HTTP 401 de la acción de login consumen intentos.
- Tras siete, ocho y nueve fallos se avisa que quedan tres, dos y un intento.
- El décimo rechazo bloquea el envío durante dos minutos y muestra un contador.
- Se comprueba el bloqueo también en el manejador de submit, no solo en el botón.
- El inicio de sesión correcto o el final del bloqueo reinician el contador.
- Errores de red, respuestas 422, 500 o 503 y validaciones locales no cuentan.

`sessionStorage` conserva únicamente `fallos` y `bloqueadoHasta` para esta pestaña,
sin registro ni contraseña. Volver desde otra pantalla o recargar no elimina el
bloqueo. Otras pestañas no comparten este contador. Si el almacenamiento no está
disponible, funciona en memoria durante el montaje del formulario.

Este es un control de interfaz. Puede evitarse haciendo peticiones directas al
backend o usando otro navegador. Para limitar ataques en producción hará falta
un control equivalente del lado del servidor; no se implementó un limitador
de backend ni una migración en este cambio.

### Archivos y motivos

- `hooks/useIntentosInicioSesion.js` (nuevo): concentra política, persistencia y
  reloj para mantener el formulario pequeño. Usa una fecha límite para que el
  contador siga siendo correcto aunque el navegador retrase los intervalos.
- `componentes/acceso/AvisoIntentos.jsx` (nuevo): presenta los intentos y minutos
  restantes con una región de estado accesible.
- `hooks/useInicioSesion.js`: registra fallos 401 y rechaza envíos bloqueados.
- `pages/inicio/IniciarSesion.jsx`: muestra el aviso y deshabilita el botón.
- `services/clienteHttp.js`: adjunta `status` al error para distinguir un rechazo
  de credenciales de un fallo de conexión; conserva las cancelaciones HTTP.

## Datos reales de MiSesion

La pantalla consulta `GET /sesiones_usuarios/mi_sesion`. El navegador envía la
cookie HttpOnly mediante el cliente HTTP existente. No se pide al frontend
elegir el registro que debe consultarse y no se utiliza el GET público de usuarios,
que devuelve una entidad con campos que no necesita esta pantalla.

El flujo hexagonal es:

```text
Router HTTP con Cookie
  → ObtenerMiSesion
      → ValidarToken / puerto de sesiones
      → ObtenerPorRegistro / puerto de usuarios
      → ActualizarActividad / puerto de sesiones
  ← ResultadoMiSesion (dataclass de aplicación)
  → MiSesionResponse (contrato HTTP)
```

El caso de uso rechaza cookies ausentes, inválidas o vencidas, sesiones revocadas
y usuarios inexistentes o inactivos. Consultar el perfil cuenta como actividad:
se usa el caso existente que renueva las sesiones temporales todavía válidas.
No se modifica la política de duración de los tres tipos de sesión.

### Archivos y motivos

- `Backend/app/application/use_cases/usuario/sesiones_usuario_UC/ObtenerMiSesion.py`
  (nuevo): valida identidad y compone los datos mediante los puertos existentes.
  No depende de FastAPI ni de PostgreSQL concreto.
- `Backend/app/application/dto/outputs/sesion/resultado_mi_sesion.py` (nuevo):
  DTO de aplicación con perfil público y fechas; no tiene secretos.
- `Backend/app/application/dto/outputs/sesion/mi_sesion_response.py` (nuevo):
  define y documenta la salida HTTP permitida.
- `sesiones_usuarios_router.py`: configura el adaptador y traduce los errores a
  HTTP 401. La ruta fija se declara antes de `/{id}` para evitar que "mi_sesion"
  se interprete como un identificador numérico.
- `services/sesiones.js`: añade la consulta del perfil, sin leer cookies desde JS.
- `hooks/useMiSesion.js` (nuevo): coordina carga, cancelación, error y reintento.
- `utils/formatearFecha.js` (nuevo): presenta fechas ISO en español y con la zona
  horaria del navegador; distingue fecha de cuenta, inicio, actividad y expiración.
- `pages/cliente/MiSesion.jsx`: presenta únicamente los datos recuperados del
  backend y sus estados de carga/error; deja de depender del perfil ficticio.

La restauración global de sesión al recargar y la revocación real al cerrar
sesión siguen siendo tareas independientes. Esta consulta no protege por sí
sola los demás endpoints existentes de administración.

## Herramientas y conceptos

No se instalaron bibliotecas nuevas. Se reutilizan React, FastAPI y las
herramientas de navegador disponibles.

- `useCallback` mantiene estable la función que actualiza el contador para no
  reiniciar su efecto por una referencia distinta en cada render.
- `sessionStorage` es una API del navegador limitada a la pestaña.
- `AbortController` cancela consultas al salir de MiSesion para evitar mostrar
  resultados antiguos o avisos de una petición que ya no interesa.
- `Intl.DateTimeFormat` es la API nativa para presentar fechas según idioma y zona.
- `Cookie` es la dependencia de FastAPI para extraer la cookie del HTTP entrante;
  su valor se entrega al caso de uso como un string, sin acoplarlo al framework.
- El reloj virtual de Playwright permitió revisar el fin de los dos minutos
  sin esperar ese tiempo real. No cambia los 120 segundos del código de producción.

## Revisión local

1. Iniciar el backend en el puerto 8000 y el frontend con `npm run dev`.
2. Enviar credenciales incorrectas diez veces y observar los avisos finales.
3. Comprobar el bloqueo, recargar la pestaña y esperar los dos minutos.
4. Entrar correctamente y abrir “Mi Sesión”.
5. En Swagger, ejecutar el login y después GET `/sesiones_usuarios/mi_sesion`
   usando el mismo host para que el navegador envíe la cookie configurada.

Resultados: lint y compilación correctos; diez rechazos reales 401, avisos de
tres/dos/un intento, bloqueo sin envío adicional, persistencia al recargar,
desbloqueo y login posterior verificados. Un 503 no consumió intentos. Perfil
real con HTTP 200, fechas, reintento de carga y rechazo sin cookie con HTTP 401
comprobados; sin secretos en el JSON ni errores JavaScript.

Se reutilizaron Chromium y Playwright, sin añadir una suite al repositorio.
La verificación usó PostgreSQL aislado con las tablas de usuario y sesión creadas
desde los modelos; no valida la cadena histórica de Alembic. La base y las
credenciales desechables se eliminaron al terminar.
