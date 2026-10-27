# Autenticación por petición e inicio de sesión sin modalidad temporal

## Comportamiento actual

Solo existen sesiones de cliente (30 días) y personal (8 horas para trabajador
y administrador). El backend determina el tipo a partir del rol consultado en
PostgreSQL. El navegador recibe el token opaco en la cookie HttpOnly `sesion`;
PostgreSQL conserva su SHA-256. Ningún archivo JavaScript lee o almacena ese token.

Al abrir o recargar la aplicación se consulta `/sesiones_usuarios/mi_sesion` una
vez en segundo plano. Si se recupera una identidad válida desde una página
pública, se abre Principal o Panel según su rol. Si una ruta privada no tiene
sesión válida, se reemplaza la dirección por Bienvenida. Mientras se desconoce
la identidad, se presenta Bienvenida sin cambiar anticipadamente la URL ni
mostrar contenido privado. No hay una pantalla de «Comprobando tu sesión».

Navegar, buscar o usar Atrás/Adelante no consulta la sesión por separado. Cada
petición a un endpoint protegido comprueba su propia autenticación antes de
ejecutar la operación. Se actualiza `ultima_actividad_en` sin modificar el
vencimiento fijo `expira_en`. Si una pantalla no hace peticiones, no detectará
el vencimiento hasta la siguiente consulta protegida.

Un 401 de una petición protegida comunica la pérdida de sesión, limpia la
identidad en React y navega a Bienvenida. Los 401 de inicio de sesión conservan
el mensaje de credenciales incorrectas y el contador de intentos del formulario.
Los errores 403, de conexión y 500 durante operaciones normales no se interpretan
como vencimiento: se muestran mediante el manejo de errores de cada módulo.
Si falla la restauración inicial desde una página privada, se vuelve a Bienvenida
sin mostrar el error de recuperación, manteniendo la decisión previa del proyecto.

## Backend: responsabilidades y archivos

- `domain/entities/usuario/sesiones_usuarios.py`: `esta_vigente(ahora)` es una regla
  independiente de HTTP y SQLAlchemy. Requiere un tipo admitido, ausencia de
  revocación y `ahora < expira_en`; al llegar a la fecha exacta ya no es válida.
- `application/use_cases/usuario/sesiones_usuario_UC/AutenticarSesion.py`: consulta
  el token por su hash mediante los puertos existentes, comprueba la sesión y
  que el usuario esté activo, registra actividad válida y devuelve únicamente
  un DTO público. No recibe objetos de FastAPI.
- `ObtenerMiSesion.py`: conserva el nombre del caso de perfil mediante la lógica
  compartida de autenticación, para no duplicar reglas.
- `ActualizarActividad.py`: comprueba la vigencia antes de escribir y no extiende
  ninguna sesión. `iniciarSesion.py` elige el tipo por rol incluso cuando el cliente
  no envía `tipo_sesion`; esto corrige el acceso anterior a `duraciones[None]`.
- `Crear.py` y los esquemas de entrada: aceptan solo cliente y personal. La expresión
  anterior `tipo_sesion not in ("personal")` era pertenencia a una cadena, no a una
  tupla, y además excluía cliente.
- `adapters/inbound/api/dependencias/sesion.py`: extrae la cookie, construye los
  repositorios, invoca el caso de uso y traduce una sesión inválida a HTTP 401.
  Las respuestas autenticadas llevan `Cache-Control: no-store`.
- `main.py`: exige esa dependencia al incluir los routers de catálogo, carrito,
  pedidos, pagos, informes y notificaciones, y en `/db-test`. Los routers de usuarios
  y sesiones la exigen por endpoint para conservar sus operaciones públicas.

Permanecen públicos `POST /usuarios/` (registro),
`POST /sesiones_usuarios/iniciar_sesion` y
`POST /sesiones_usuarios/cerrar_sesion` (cierre idempotente). La documentación de
FastAPI sigue disponible. El resto de operaciones de la API exige sesión vigente.
Esto añade autenticación; no implementa una nueva matriz de permisos por rol o
propiedad de cada recurso. Esa autorización debe concretarse en los módulos
correspondientes antes de exponerlos en producción.

## Frontend: responsabilidades y archivos

- `services/clienteHttp.js`: conserva `credentials: "include"`, normaliza errores y
  comunica los 401 protegidos. La opción interna `requiereSesion: false` distingue
  las peticiones públicas y la restauración, que maneja su propio resultado;
  esta opción se retira antes de invocar `fetch`.
- `services/eventosSesion.js`: canal pequeño de suscripción mediante funciones
  callback. No importa React ni conoce las rutas. Su número de versión impide
  que una respuesta antigua cierre un inicio de sesión posterior; no es un token
  y no contiene credenciales.
- `hooks/useSesionAutenticada.js`: se suscribe al canal, recupera la identidad al
  montar la aplicación y coordina las redirecciones mediante `useEffect`.
- `hooks/useAccion.js`: confirma una nueva versión tras el login explícito o el
  login automático posterior al registro.
- `App.jsx`: elimina el texto condicional incrustado en JSX y la pantalla de espera.
  El archivo del proyecto es `.jsx`, no `.tsx`. Las interfaces privadas mantienen
  su estructura y no se desmontan para comprobar una sesión al navegar.
- `pages/inicio/IniciarSesion.jsx`, `componentes/componentes.jsx` y
  `styles/acceso.css`: título mayor, campos rectos con texto normal alineado a la
  izquierda, botón y enlace inferior centrados y adaptación móvil. La clase
  `acceso-inicio` limita los cambios visuales al login. Se retiran los estilos
  de la opción eliminada. El botón de volver y la validación de intentos permanecen.

El enlace «¿Olvidaste tu contraseña?» conserva la posición de la referencia.
Su acción muestra el aviso existente de operación no disponible: no se implementa
un flujo ficticio de recuperación ni se envían correos.

## Migración y puesta en marcha

La revisión `fdb0c6a66c66` del commit anterior contiene `pass` en ambas direcciones:
no cambia PostgreSQL. Se conserva como parte de la historia y se añade
`b7d91a2c4e60` después de ella, para funcionar también si la revisión vacía ya
está registrada en tu base.

La nueva revisión elimina la restricción anterior, revoca las sesiones de la
modalidad retirada y las clasifica como cliente o personal según su usuario para
conservar el historial. Después impone la misma restricción del modelo actual.
No convierte accesos antiguos en sesiones vigentes. Su downgrade restituye los
tipos permitidos por el esquema, pero no reactiva sesiones ni reconstruye su tipo
histórico original.

Con tu base configurada y las revisiones anteriores aplicadas, desde `Backend`:

```bash
alembic upgrade head
```

Esta revisión no corrige problemas históricos de migraciones anteriores. Si una
instalación desde cero falla antes de alcanzarla, hay que resolver esa revisión
previa; no utilizar `stamp` para saltarla en una base real.

Reinicia el backend y ejecuta el frontend normalmente. No se añaden dependencias
de Python ni de npm. Swagger envía la cookie después de iniciar sesión desde el
mismo navegador; las peticiones protegidas sin cookie responden 401.

## Herramientas y conceptos utilizados

- `Depends`: FastAPI resuelve y ejecuta la dependencia antes del endpoint. Al
  registrarla en un router se aplica a sus operaciones sin copiar la validación.
- `Literal["cliente", "personal"]`: restringe los valores del DTO HTTP mediante
  Pydantic; un tipo retirado responde 422 antes de ejecutar el caso de uso.
- Suscripción y callback: una función se registra para recibir una notificación;
  la limpieza de `useEffect` retira esa suscripción al desmontar el componente.
- `Set`: colección sin elementos repetidos, usada para guardar suscriptores.

## Verificación realizada

`npm run lint`, `npm run build` y revisión de diferencias sin conflictos. Revisión
manual con FastAPI, PostgreSQL aislado y Chromium: tres roles, duraciones fijas,
actividad, anonimato, usuario suspendido, revocación, vencimiento y redirección,
contraseña incorrecta sin redirección, restauración y navegación sin consultas
adicionales de sesión. El esquema OpenAPI muestra 84 operaciones protegidas.
Se revisó el formulario en escritorio, tableta y móvil, sin desbordamiento horizontal.

La nueva migración se verificó con upgrade/downgrade/upgrade desde la revisión
anterior en una base aislada preparada para la revisión, incluyendo registros de
la modalidad retirada. Esto no equivale a validar toda la cadena histórica desde
cero. No se añadieron archivos de tests ni datos de ejemplo al código de la app.
