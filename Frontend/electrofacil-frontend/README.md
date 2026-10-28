# ElectroFacil

## Estado actual

La autenticación por petición y el diseño actual del login se explican en
[README-autenticacion-peticiones.md](../../README-autenticacion-peticiones.md).
Solo se admiten sesiones de cliente y personal. La restauración inicial ocurre
en segundo plano; navegar no muestra una pantalla de comprobación.

La autenticación, registro, restauración de sesión, perfil y cierre de sesión
usan el backend. El catálogo y la barra lateral cargan categorías reales mediante
`GET /categorias/`. No hay datos de ejemplo ni operaciones que creen registros
locales como sustituto de la base de datos.

Productos, pedidos, reembolsos, usuarios de administración, movimientos y carrito
conservan sus interfaces y formatos de presentación, pero reciben listas vacías
hasta conectar sus servicios. Los botones de operaciones pendientes muestran
que todavía no están disponibles. En esta etapa solo se conecta la lectura de
categorías; no se conectan altas, edición ni eliminación de catálogo.

La explicación de los cambios está en [README-categorias-reales.md](./README-categorias-reales.md).

## Ejecutar

1. Inicia el backend con su `DATABASE_URL` apuntando a tu base existente y en el
   puerto 8000. No se incluyen valores de conexión ni credenciales en este README.
2. Con Node.js 22.12 o posterior, desde esta carpeta ejecuta:

```bash
npm ci
npm run dev
```

3. Inicia sesión. Las categorías se consultan al recuperar o crear una sesión.
   Recargar vuelve a consultar el backend; no hay una lista local de respaldo.

Por defecto, el cliente usa `/api` y el proxy de Vite reenvía las peticiones al
backend. Una `VITE_API_URL` configurada en `.env.local` tiene prioridad y requiere
una URL válida y CORS compatible si utiliza otro origen. No pongas contraseñas
ni tokens en variables VITE, porque se incorporan al frontend.

En producción se necesita el proxy `/api`, un fallback a index.html para las
rutas de interfaz y cookies seguras por HTTPS. La configuración de Vite es solo
de desarrollo. El bloqueo histórico de Alembic se documenta en
[README-ajustes-sesiones-password.md](./README-ajustes-sesiones-password.md);
no se modificaron migraciones en esta etapa.

## Organización

- `services/`: transporte HTTP y contratos de cada módulo conectado.
- `hooks/`: coordinación de consultas, autenticación, navegación y acciones.
- `app/`: rutas, vistas y contratos vacíos de los módulos pendientes.
- `pages/`: interfaces; mantienen las mismas clases, tablas, tarjetas y formularios.
- `componentes/`: presentación compartida, filtros, barras y estados de consulta.

`useAccion` conserva el switch y las operaciones reales de autenticación. Las
acciones sin servicio muestran un aviso sin modificar listas ni fabricar IDs.
El callback opcional `onAccion` mantiene su contrato de reemplazo del coordinador.
Los informes pueden recibirse por props cuando exista una fuente real.

## Navegación y verificación

La URL indica la pantalla, por ejemplo `/Principal`, `/Categoria/1`, `/MiSesion`
y `/MisPedidos`. Atrás/Adelante y Volver utilizan el historial del navegador.
Los datos de detalle se buscan en las fuentes actuales, no en snapshots antiguos.

```bash
npm run lint
npm run build
```

Los documentos anteriores de cambios describen etapas históricas. Las referencias
que tengan a archivos eliminados no representan instrucciones actuales:
[historial v3](./README-cambios-inicio-sesion-v3.md),
[rutas y registro](./README-rutas-y-registro.md),
[intentos y perfil](./README-intentos-y-mi-sesion.md).

## Decisiones del PDF

- Los carritos y la confirmación se incorporaron a partir de los tres layouts posteriores. No hay pantalla propia de cambio de contraseña ni QR.
- Las cajas de imagen quedan como marcadores, porque el PDF no incluye fotos de productos.
- El formulario de crear cuenta conserva el botón “INICIAR SESIÓN” tal como aparece en la página 5.
- Las páginas de edición reutilizan los formularios de alta, pues no tienen layout separado.
- Se conserva la combinación de acciones por producto de las páginas 18 y 21, aunque sus rótulos sean distintos entre filas. La regla real debe definirse en el backend.
- En los encabezados del trabajador se usa el botón visible “Panel del trabajador”; se omiten los textos de cliente superpuestos que aparecen en la extracción del PDF.
- El catálogo muestra las categorías devueltas por la API. Los productos y otros módulos se mantienen vacíos hasta conectar sus servicios.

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

Lint y compilación correctos. Se revisó con navegador la lectura de categorías
contra FastAPI y PostgreSQL aislado, incluida la paginación, recarga, error y
reintento, y la conservación de las interfaces de los módulos vacíos. Véase
[README-categorias-reales.md](./README-categorias-reales.md).
