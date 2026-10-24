# ElectroFacil — layouts React

La navegación con URLs y el historial del navegador, la restauración de sesión
al recargar y las validaciones nuevas de registro están documentadas en
[README-rutas-y-registro.md](./README-rutas-y-registro.md).

El bloqueo de diez intentos de login, los dos minutos de espera y la carga del
perfil autenticado se explican en [README-intentos-y-mi-sesion.md](./README-intentos-y-mi-sesion.md).

Los títulos, la selección de sesión según el rol, la expiración temporal por inactividad
y la actualización de contraseñas se detallan en
[README-ajustes-sesiones-password.md](./README-ajustes-sesiones-password.md).

La reorganización de `useAccion`, los datos de prueba y el registro con inicio
de sesión automático se explica en [README-cambios-inicio-sesion-v3.md](./README-cambios-inicio-sesion-v3.md).

## Inicio de sesión conectado

El formulario llama a `POST /sesiones_usuarios/iniciar_sesion` y navega solo
cuando FastAPI confirma la autenticación. El registro también usa el cliente
HTTP compartido. Los demás módulos continúan utilizando sus datos de demostración.

1. Inicia el backend en el puerto 8000 con `DATABASE_URL` configurada y una base
   que tenga aplicadas sus migraciones. La cookie actual usa HTTP para desarrollo;
   en producción debe configurarse `secure=True` y utilizar HTTPS.
2. Desde esta carpeta ejecuta `npm ci` y `npm run dev`.
3. Por defecto, las peticiones usan `/api`. El proxy de Vite elimina ese prefijo
   y reenvía la petición a `http://127.0.0.1:8000`. Esto mantiene la cookie en el
   mismo sitio que la interfaz, tanto al abrirla por localhost como por 127.0.0.1.
4. Si necesitas una URL directa, define `VITE_API_URL` en `.env.local`, reinicia
   Vite y permite el origen exacto del frontend en `CORS_ORIGINS` del backend.
   Debe incluirse `allow_credentials=True`. Usa nombres de host compatibles para
   que la política SameSite del navegador permita la cookie.

El proxy de Vite es solo de desarrollo. En producción configura un proxy `/api`
en el servidor web o la URL y CORS correspondientes. `vite preview` no prepara
esa infraestructura de producción.

### Responsabilidades

- `services/clienteHttp.js`: conexión, JSON, cookies y errores HTTP comunes.
- `services/sesiones.js`: contrato de la petición de inicio de sesión.
- `services/usuarios.js`: contrato de registro, reutilizando el mismo transporte.
- `hooks/useInicioSesion.js`: validación, error y estado de envío del formulario.
- `hooks/useNavegacion.js`: historial interno, selección y estado de navegación.
- `componentes/acceso/`: botón de regreso y opción de sesión temporal compartidos.
- `styles/acceso.css`: diseño adaptable de las pantallas de acceso.
- `hooks/useAccion.js`: conserva el switch y coordina registro, login y acciones de demostración.
- `hooks/useDatosPrueba.js`: inicializa los datos y estados de los módulos de demostración.
- `App.jsx`: conecta los hooks; usa la respuesta del backend para el rol y destino.

No se almacena el token en localStorage ni en estado de React. La cookie es
HttpOnly. La sesión visual se recupera al recargar mediante el perfil autenticado
y el cierre de sesión ya revoca el registro y elimina la cookie. Registrar
actividad automáticamente en las demás operaciones protegidas sigue pendiente.
El caso de uso
`ActualizarActividad` registra la actividad y renueva el vencimiento temporal
a 15 minutos desde la última actividad válida. Las sesiones normales conservan
su vencimiento fijo y se asignan desde el rol autenticado:
cliente, 30 días; trabajador y administrador (personal), 8 horas.

### Limitación encontrada al preparar una base nueva

La migración histórica `656cbeaa8c05` intenta añadir una restricción de estados
de texto cuando la columna todavía es booleana. Esto impide ejecutar toda la
cadena desde una base vacía. No se modificaron las migraciones. La revisión del
login se realizó con FastAPI y PostgreSQL en una base desechable con las tablas
de usuario y sesión creadas desde los modelos; no valida la cadena de Alembic.

## Pantallas añadidas

- `cliente/Carrito.jsx`: cantidades, quitar producto, total, pago virtual/manual y horario de recolección.
- `cliente/PedidoRealizado.jsx`: confirmación visual y botones de detalle, QR y regreso a principal.
- `trabajador/Carrito.jsx`: pedido en mostrador, con pago físico mostrado en el resumen.
- La barra superior del trabajador muestra siempre los botones de panel y carrito. El producto del cliente se añade a su carrito; «Añadir al pedido físico» añade al carrito del trabajador.
- «Continuar / pagar» crea un pedido en memoria y abre la confirmación; «Continuar» del trabajador crea uno de prueba y abre su detalle. No se procesa pago, no se valida disponibilidad de franjas y no se llama al backend. QR queda pendiente de conexión.
- La pantalla se toma de la URL mediante `useNavegacion` y la sesión se restaura por cookie. Las pantallas se eligen por nombre en los objetos `vistasCliente`, `vistasTrabajador` y `vistasAdministrador`.

Conversión de las 27 pantallas del PDF, sin diseño adicional. Las páginas 1, 6, 15 y 29 son separadores; la 32 está vacía. Se conserva blanco, negro y gris azulado `#c8d1d9` extraído del PDF, la distribución y el orden de controles. El CSS sólo resuelve acomodo, tamaños, bordes y adaptación a pantallas pequeñas.

## Ejecutar

Con Node.js 22.12 o posterior, abre una terminal dentro de esta carpeta:

```bash
npm install
npm run dev
```

Abre la URL que muestre Vite (normalmente http://localhost:5173).

- Cliente: `/`.
- Trabajador: `/?rol=trabajador`.
- Administrador: `/?rol=administrador`.

Estos perfiles son accesos de prueba; no verifican permisos. En el inicio de sesión de prueba se admite cualquier registro y contraseña no vacíos. No hay autenticación real.

Para compilar: `npm run build`.

## Organización

Las únicas cuatro carpetas de código son `cliente`, `trabajador`, `administrador` y `barras`. En la raíz están la entrada, navegación (`App.jsx`), estilos mínimos, componentes repetidos y datos ficticios. Cada pantalla tiene su propio `.jsx`; trabajador reutiliza las pantallas de catálogo y detalle del cliente. Administrador reutiliza las operaciones del trabajador y añade usuarios.

## Funcionalidades de prueba

- Navegación entre pantallas, buscador por nombre, selección de categoría y producto, sidebar plegable.
- Formularios con inputs, contraseña, email, números, select, textarea y archivo de imagen.
- Alta, edición y eliminación de productos/categorías en memoria; no se elimina una categoría con productos.
- Filtros de pedidos, reembolsos, movimientos y usuarios.
- Marcar pedido listo, aceptar/denegar reembolsos, cerrar sesión de prueba de un usuario y suspender/reactivar, sólo en memoria.
- Visor PDF si se suministra `informes` a `App`, con objetos `{tipo,fecha,desde,hasta,url}`.

Al recargar se restablecen los datos de `datos.js`. No se guarda nada en base de datos ni localStorage. No se realizan cobros, reembolsos, verificaciones de identidad ni entregas reales.

## Conectar funcionalidades

Los botones pasan por `accion(nombre, datos)` en `App.jsx`. Puedes sustituir cada rama por llamadas a tu backend, o pasar `<App onAccion={tuFuncion} />`: esa función recibe el nombre y los datos y reemplaza las acciones de demostración. Si usas ese callback, también debes conectar la actualización de estado y navegación según tu API; no se hace automáticamente. Las pantallas reciben datos y callbacks por props.

QR, cámara, código de recolección, contraseña de cliente, cambiar contraseña y acciones individuales de detalles quedan como callbacks. Se muestra un aviso de pendiente de conexión: no se simula que un QR o una contraseña hayan sido validados. Las contraseñas no se registran ni persisten.

## Decisiones del PDF

- Los carritos y la confirmación se incorporaron a partir de los tres layouts posteriores. No hay pantalla propia de cambio de contraseña ni QR.
- Las cajas de imagen quedan como marcadores, porque el PDF no incluye fotos de productos.
- El formulario de crear cuenta conserva el botón “INICIAR SESIÓN” tal como aparece en la página 5.
- Las páginas de edición reutilizan los formularios de alta, pues no tienen layout separado.
- Se conserva la combinación de acciones por producto de las páginas 18 y 21, aunque sus rótulos sean distintos entre filas. La regla real debe definirse en el backend.
- En los encabezados del trabajador se usa el botón visible “Panel del trabajador”; se omiten los textos de cliente superpuestos que aparecen en la extracción del PDF.
- El catálogo inicial muestra doce categorías. La primera contiene ocho productos de prueba; las demás están vacías para permitir probar altas.

## Correspondencia con el PDF

| Página | Archivo |
|---|---|
| 2 | `cliente/Bienvenida.jsx` |
| 3 | `cliente/Acceso.jsx` |
| 4 | `cliente/IniciarSesion.jsx` |
| 5 | `cliente/Registro.jsx` |
| 7 | `cliente/Principal.jsx` |
| 8 | `cliente/Categoria.jsx` |
| 9 | `cliente/Producto.jsx` |
| 10 | `cliente/MisPedidos.jsx` |
| 11 | `cliente/DetallePedido.jsx` |
| 12 | `cliente/MiSesion.jsx` |
| 13 | `cliente/MisReembolsos.jsx` |
| 14 | `cliente/DetalleReembolso.jsx` |
| 16 | `trabajador/Panel.jsx` |
| 17 | `trabajador/Pedidos.jsx` |
| 18 | `trabajador/DetallePedido.jsx` |
| 19 | `trabajador/FinalizarPedido.jsx` |
| 20 | `trabajador/Reembolsos.jsx` |
| 21 | `trabajador/DetalleReembolso.jsx` |
| 22 | `trabajador/Categoria.jsx` |
| 23 | `trabajador/Producto.jsx` |
| 24 | `trabajador/Inventario.jsx` |
| 25 | `trabajador/AnadirProducto.jsx` |
| 26 | `trabajador/AnadirCategoria.jsx` |
| 27 | `trabajador/Historial.jsx` |
| 28 | `trabajador/Informes.jsx` |
| 30 | `administrador/Panel.jsx` |
| 31 | `administrador/Usuarios.jsx` |

## Verificación realizada

Compilación de producción completada sin errores; renderizado React de las 27 pantallas anteriores y de los dos carritos y la confirmación revisado. No se completó una prueba interactiva en navegador en este entorno.
