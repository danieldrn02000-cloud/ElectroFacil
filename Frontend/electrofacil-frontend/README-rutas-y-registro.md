# Rutas del navegador, restauración de sesión y registro de clientes

> Documento histórico: los módulos locales de demostración y sus dependencias
> ya fueron retirados. Consulta [el estado actual](./README-categorias-reales.md).

## Reglas leídas y alcance

Se aplicaron las instrucciones de `.agents/skills/Skill para desarrollar ElectroFacil.md`.
Se conservan los comentarios, el switch de acciones y la arquitectura hexagonal.
No se instalaron bibliotecas de rutas ni otras dependencias.

## Direcciones e historial

`src/app/rutas.js` define los nombres de páginas y sus direcciones. Se usan los
nombres de las vistas, por ejemplo `/Principal`, `/MisPedidos`, `/MiSesion`,
`/Carrito`, `/Panel`, `/Inventario`, `/IniciarSesion` y `/Registro`. Se aceptan
también mayúsculas/minúsculas distintas, como `/principal` y `/Misesion`.
`/Productos` es un listado general nuevo que reutiliza el componente de catálogo.

Los detalles incluyen un identificador: `/Categoria/1`, `/Producto/1`,
`/DetallePedido/1`, `/DetalleReembolso/1`. Al editar un producto o categoría
también se incluye su ID; sin ID, `AnadirProducto` y `AnadirCategoria` son altas.
Los enlaces que no existen o cuyos datos no están disponibles muestran un aviso
sin provocar una excepción ni añadir un botón de navegación.

`useNavegacion` utiliza la API nativa History:

- `pushState`: crea una entrada al navegar dentro de la aplicación.
- `replaceState`: reemplaza la entrada actual al autenticar, redirigir o cambiar
  datos de la selección, evitando duplicar una misma dirección.
- `popstate`: escucha Atrás/Adelante del navegador y actualiza React.
- `history.state`: conserva únicamente la selección visual del detalle para esa
  entrada de historial. No contiene credenciales, cookies ni un rol autorizado.

La búsqueda se conserva como `?buscar=texto`. Al abrir directamente un detalle,
si no hay selección guardada se busca el ID en los módulos disponibles.
Se conserva el botón Volver en acceso, login y registro. Utiliza el mismo
historial nativo que los controles Atrás/Adelante del navegador. Si la pestaña
no tiene una entrada anterior, abre Acceso (o Bienvenida desde Acceso).

Conservar una URL no hace persistentes los módulos de demostración: sus listas
y carritos todavía se reinician al recargar. Un detalle guardado en esa entrada
de historial puede reconstruirse visualmente; los datos reales deberán cargarse
desde sus APIs cuando se conecten esos módulos. Las selecciones actuales son
datos de demostración, no un mecanismo de autorización del backend.

## Sesión al recargar

`useSesionAutenticada` consulta `/sesiones_usuarios/mi_sesion` al montar la app,
sin caché HTTP y con la cookie HttpOnly existente. Mientras espera, no se muestra
contenido privado. Si la cookie es válida se recuperan perfil y rol y se conserva
la ruta. El rol no se toma del parámetro `?rol=` ni del almacenamiento local.

Sin sesión, una ruta privada dirige a `/IniciarSesion`. Con sesión, las pantallas
de acceso dirigen al inicio correspondiente al rol. Un error de conexión o de
servidor durante la restauración conserva la URL y muestra un error, en vez de
tratarlo como si las credenciales fueran incorrectas. Se puede recargar desde el
navegador para volver a comprobar. Estas comprobaciones de interfaz no sustituyen
la autorización de los demás endpoints del backend.

Cuando MiSesion detecta un 401 invalida también el estado de autenticación para
evitar que el guard de rutas considere vigente una sesión vencida.

### Cierre real necesario

El cierre anterior solo cambiaba la pantalla. Al restaurar cookies, eso abriría
otra vez la misma sesión después de recargar. Por eso se añadió el caso de uso
`CerrarMiSesion`, que reutiliza ValidarToken y Revocar a través del puerto de
sesiones, y el endpoint `POST /sesiones_usuarios/cerrar_sesion`.

El router elimina la cookie y devuelve 204. Solo después el frontend borra su
estado y abre Acceso. Si falla la petición se muestra un aviso y no se simula
un cierre exitoso. No se modificaron las duraciones de sesión.

## Validación del registro nuevo

`utils/validarRegistroCliente.js` valida antes de enviar HTTP:

1. Exactamente **ocho dígitos** ASCII, sin signos, puntos ni notación científica.
2. Año de ingreso `2000 + primeros dos dígitos` entre el año actual menos seis
   y el año actual, ambos inclusive. Se rechazan también años futuros.
3. Nombre y apellidos con letras Unicode y espacios entre palabras. Se permiten
   nombres compuestos, acentos y ñ; no números, guiones ni otros signos.
4. Un correo con dominio exacto `@ceti.mx`, sin importar mayúsculas/minúsculas.
   No se acepta `@ceti.mx.otro-dominio` ni una dirección que solo contenga ese texto.
5. El correo debe contener el registro completo en su identificador, antes del
   dominio; para `22300925`, por ejemplo, `a22300925@ceti.mx`.

El registro `22300925` tiene ocho dígitos y representa el año 2022. Si el año
actual es 2026, se aceptan años 2020–2026.

El formulario usa `noValidate` para presentar esos fallos mediante el mensaje
inline propio; conserva también las validaciones de contraseña y confirmación.
No convierte el registro a Number hasta haber comprobado el texto completo.
`normalize("NFC")` permite tratar igual letras acentuadas compuestas de formas
Unicode equivalentes. El año del frontend se calcula con el reloj del navegador.

### Ajuste de backend imprescindible

Crear usa la regla de dominio `app/domain/validators/registro_cliente.py`, con
ocho dígitos y las mismas restricciones de año, nombre y correo para clientes,
incluida la presencia del número de registro en el correo.
El año de servidor se calcula en la zona de la comunidad escolar, México.
Las validaciones de seguridad no dependen exclusivamente del navegador.

`Actualizar.py` se conserva sin modificaciones, según la indicación del usuario.
No se cambian claves, no se migran registros y no se impone la antigüedad de alta
a cuentas existentes.
Trabajador y administrador conservan sus reglas previas de identificación.

## Archivos principales

- `app/rutas.js`: direcciones, páginas públicas y recuperación de selección.
- `hooks/useNavegacion.js`: conexión entre History y el estado visual.
- `hooks/useSesionAutenticada.js` (nuevo): restauración y guard de rutas.
- `pages/cliente/Productos.jsx` (nuevo): listado general reutilizando Categoria.
- `componentes/PaginaNoDisponible.jsx` (nuevo): ruta o recurso inexistente.
- `utils/validarRegistroCliente.js` (nuevo): validación del formulario.
- `domain/validators/registro_cliente.py` (nuevo): regla independiente del framework.
- `CerrarMiSesion.py` (nuevo): revocación sin acoplamiento a HTTP.
- `App.jsx`: compone los hooks y resuelve la vista y selección de la URL.

## Desarrollo y publicación futura

Se corrigió la URL de respaldo de `clienteHttp.js` a `/api`: `localhost:8000`
sin protocolo no es una URL HTTP válida para fetch. El proxy existente de Vite
envía `/api` al backend en el equipo de desarrollo; el segundo equipo usa la
dirección LAN del frontend. Una `VITE_API_URL` configurada sigue teniendo prioridad
y debe ser una URL completa válida si apunta a otro origen, con CORS compatible.

Vite admite la recarga de rutas de la SPA durante desarrollo. En producción,
el servidor web debe devolver index.html para las rutas de interfaz y conservar
las rutas de API y archivos estáticos. Ejemplo orientativo con Nginx:

```nginx
location /api/ {
    proxy_pass http://127.0.0.1:8000/;
}
location / {
    try_files $uri $uri/ /index.html;
}
```

No se desplegó ni modificó un servidor de producción. Se conserva la cookie
de desarrollo por HTTP; para producción se necesita HTTPS y secure=True.
El bloqueo histórico de Alembic no fue modificado ni resuelto por estos cambios.

## Verificación

Lint y compilación correctos. Se revisaron en navegador: casos inválidos
del formulario sin enviar HTTP; alta real de ocho dígitos y login automático;
recarga de Principal, detalle, MisPedidos y MiSesion; Atrás/Adelante; enlace
directo /productos; recuperación del rol de trabajador; cierre real y rechazo
posterior de rutas privadas. No hubo errores JavaScript.
También se comprobaron siete rechazos HTTP directos en el backend, el límite
inclusivo de seis años y la conservación de la URL ante un error 503 de restauración.

La revisión final comprueba además el alta de ocho dígitos, el correo con registro
coincidente y no coincidente, el rechazo de nueve dígitos en frontend y backend,
y el botón Volver en las tres pantallas públicas. `Actualizar.py` no forma parte
de los cambios.

Se reutilizaron Chromium y Playwright disponibles, sin añadir una suite de
pruebas. El backend se revisó con tablas de usuario y sesión creadas desde los
modelos en PostgreSQL aislado; esto no valida la cadena histórica de migraciones.
La base y las credenciales de revisión se eliminaron al finalizar.
