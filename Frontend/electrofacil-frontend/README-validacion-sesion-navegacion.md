# Comprobación de sesión al navegar

> Documento histórico: el flujo que sigue fue sustituido por autenticación en
> cada petición protegida, sin comprobaciones adicionales al navegar y sin la
> modalidad temporal. Consulta [el flujo actual](../../README-autenticacion-peticiones.md).

## Comportamiento

Cada navegación consulta `GET /api/sesiones_usuarios/mi_sesion` usando la cookie
HttpOnly. Esto incluye recargar, cambiar entre categorías y usar Atrás/Adelante.
La pantalla espera esa respuesta antes de mostrar su contenido.

El backend valida el token, la vigencia y el estado activo del usuario; después
actualiza `ultima_actividad_en`. Si la sesión es temporal, también establece
`expira_en` a 15 minutos desde esa nueva actividad. Al cumplirse 15 minutos desde
la actividad anterior se rechaza la sesión, aunque `expira_en` tuviera por error
una fecha posterior. Una sesión vencida no se renueva.

Cliente mantiene su vencimiento fijo de 30 días y personal el de 8 horas desde
el inicio de sesión. Si no se puede recuperar la sesión (401, error del servidor
o fallo de conexión), se limpia la identidad en React y una ruta privada redirige
a `Bienvenida`, sin mostrar un mensaje de error de recuperación. Las páginas
públicas siguen disponibles; si ya está en Bienvenida, no se vuelve a redirigir.
Un fallo de conexión no revoca la sesión del backend ni elimina su cookie.

La redirección vive en un `useEffect` de `useSesionAutenticada`, después del
renderizado. No debe llamarse a `navegar()` directamente desde el cuerpo de
`App`: modifica el estado durante el renderizado y puede causar un bucle.

Esta comprobación registra la navegación como actividad. No hay un temporizador
que envíe peticiones periódicas ni se cuenta el movimiento del ratón como actividad.
Si se deja una página abierta, la comprobación se produce en la siguiente
navegación; abrir Mi sesión también consulta el mismo endpoint.

## Responsabilidades y motivo de los cambios

- `useNavegacion.js` expone el objeto `ruta` existente. Cada navegación produce
  una referencia nueva, incluso si cambia solo el ID de una categoría o se vuelve
  a una dirección ya visitada.
- `useSesionAutenticada.js` usa esa referencia como dependencia de `useEffect`.
  Asocia cada respuesta con la navegación que la originó para evitar mostrar
  contenido autorizado por una respuesta anterior. `AbortController` cancela
  consultas que ya no corresponden a la ruta actual. El perfil se actualiza sin
  cambiar innecesariamente la identidad usada para consultar categorías.
- `App.jsx` entrega la ruta al hook y conserva las interfaces y sus controles.
- `SesionUsuario.esta_vigente(ahora)` concentra la regla de vigencia en el dominio.
  `timedelta(minutes=15)` representa una duración que se suma a la última actividad.
- `ValidarToken` y `ActualizarActividad` utilizan esa misma regla. El segundo la
  comprueba antes de escribir, también cuando se invoca desde otro caso de uso.

No se añaden dependencias, tablas ni migraciones. La comprobación de navegación
no sustituye la autorización que corresponda a cada endpoint de negocio.

## Revisión manual

1. Inicia sesión y navega entre Principal, categorías y Mi sesión. En la pestaña
   Red del navegador aparece la consulta `mi_sesion` en cada navegación; las fechas
   de actividad se actualizan en la base de datos.
2. Usa Atrás/Adelante y recarga una URL privada: también se comprueba la sesión.
3. Con una sesión temporal, espera 15 minutos sin consultar el backend y navega:
   debe responder 401 y regresar a Bienvenida sin renovar la actividad.
4. Navega antes de esos 15 minutos: la última actividad cambia y el vencimiento
   temporal queda 15 minutos después de esa actividad.
5. Con cliente o personal, comprueba que cambia la última actividad pero no la
   fecha de vencimiento original.
6. Detén el backend y navega a una ruta privada: vuelve a Bienvenida sin mostrar
   un error de recuperación. Acceso, registro e inicio de sesión siguen accesibles.
   Reinícialo y recarga para volver a comprobar la cookie.
