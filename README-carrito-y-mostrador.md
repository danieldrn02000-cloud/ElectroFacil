# Carrito y ventas en mostrador

Clientes, trabajadores y administradores tienen un carrito propio persistido. Añadir un producto crea el carrito activo si no existe y suma cantidades si el producto ya está incluido. Quitar un artículo lo desactiva; añadirlo de nuevo lo reactiva en ese carrito. El carrito no reserva ni descuenta existencias. Se valida producto/categoría activos y cantidad disponible (`stock_fisico - stock_reservado`).

## Venta del personal

1. Añadir productos desde su detalle y abrir Carrito.
2. Ajustar cantidades y elegir Efectivo o Tarjeta.
3. Continuar abre el diálogo de confirmación. Cancelar o Escape conservan el carrito sin crear una venta.
4. Marcar como ENTREGADO crea el pedido y sus detalles históricos, registra el movimiento de inventario y la entrega, descuenta el stock físico y desactiva carrito y artículos, todo en una transacción.
5. Al añadir el siguiente producto se crea otro carrito con artículos nuevos. Los anteriores quedan como historial.

`ordenes_pedido.metodo_pago` guarda `pago fisico con efectivo` o `pago fisico con tarjeta`. `estado_pedido` y `estado_pago` quedan en `finalizado`; `entregado_en` registra la entrega. No se crean franjas de recolección para una venta inmediata. La tabla `pago_virtual` no se escribe en este flujo: efectivo y tarjeta física se registran únicamente en el pedido.

El total y los precios provienen de PostgreSQL. La revisión del carrito impide confirmar cantidades o precios distintos de los mostrados. Los bloqueos de productos ordenados evitan vender stock reservado o vender dos veces la última unidad. Un reintento del mismo carrito devuelve el mismo pedido sin descontar existencias nuevamente. Una edición del catálogo lee el stock bajo bloqueo para conservar ventas concurrentes al cambiar otros campos.

## Clientes y horarios

La selección es visual por ahora: **Continuar está deshabilitado** y la API también rechaza ventas hechas por clientes. No crea pedidos, franjas persistentes, pagos ni reservas para ellos.

Los horarios se calculan con el reloj del servidor en `America/Mexico_City`: desde hoy hasta la fecha de hoy más 14 días, de lunes a viernes. Las franjas duran 10 minutos y deben caber entre 08:00 y 17:00: la última empieza a las 16:50. Se exige una antelación **mayor que 10 minutos**, siguiendo los ejemplos solicitados:

- Miércoles 11:04: primera opción 11:20.
- Miércoles 11:10: primera opción 11:30; 11:20 queda excluida.
- Después del cierre o en fin de semana: solo aparecen los siguientes días laborables dentro del límite.

Se actualizan al entrar, recuperar foco, abrir los selectores o pulsar Actualizar horarios. El selector descarta franjas vencidas usando el tiempo transcurrido desde la lectura del reloj del servidor. No hay sondeo periódico de horarios ni de sesiones.

## Migración

Nueva revisión: `e42b0c916ad8`, posterior a `d891e3a720f6`. Amplía los métodos de pago, añade `ordenes_pedido.carrito_id` con FK y unicidad, y permite `franja_id` NULL únicamente para los nuevos métodos de mostrador. Los pedidos anteriores conservan sus datos.

Con el entorno virtual activo y una base ya gestionada por Alembic en la revisión anterior:

```bash
cd Backend
alembic current
alembic upgrade head
```

Si la base tiene tablas pero todavía no usa Alembic, primero hay que contrastar su esquema con las revisiones; no ejecutar `stamp head` para omitir cambios pendientes. No se han cambiado archivos `.env` ni aplicado la migración a tu base externa. Se verificó upgrade/downgrade/upgrade en PostgreSQL aislado. El downgrade se detiene si hay ventas cuyo método u origen se perderían.

No se requieren bibliotecas nuevas: se utilizan React, FastAPI, SQLAlchemy, Alembic y la biblioteca estándar de Python existentes. La ventana emergente usa el elemento HTML `dialog`, que contiene el foco y permite cancelar con Escape.

## API y responsabilidades

| Ruta | Operación |
| --- | --- |
| `GET /mi-carrito` | Carrito propio, artículos, total y revisión coherentes. No crea un carrito vacío. |
| `POST /mi-carrito/items` | Añade `{producto_id, cantidad}`; cantidad predeterminada 1. |
| `PATCH /mi-carrito/items/{id}` | Ajusta una unidad con `{delta: 1}` o `{delta: -1}`. |
| `DELETE /mi-carrito/items/{id}` | Retira un artículo del carrito propio. |
| `GET /mi-carrito/horarios` | Calcula fechas y franjas sin escribir datos. |
| `POST /mi-carrito/mostrador` | Personal: confirma `{carrito_id, revision, metodo: "efectivo" o "tarjeta"}`. |

El caso `GestionarCarrito` coordina el puerto; las políticas calculan revisiones, totales, existencias y horarios; `PostgresCarritoActualRepository` implementa propiedad, bloqueos y transacción. React separa servicios HTTP, coordinación de acciones y presentación. No se aceptan propietario, precio, total o estados enviados por el navegador.

Las escrituras CRUD antiguas de carritos, artículos, pedidos, detalles, historial y movimientos quedan deshabilitadas para impedir saltarse el cierre transaccional y alterar stock o pedidos directamente. Sus lecturas quedan para personal; las interfaces siguen usando las proyecciones autorizadas de `/lecturas` y el nuevo `/mi-carrito`.

La sesión se comprueba al navegar con `mi_sesion` y en cada petición protegida. Se retiraron `useVigenciaSesion.js`, su servicio y el endpoint de sondeo.

## Validación

Se comprobaron API y PostgreSQL aislado: propiedad, roles, entradas inválidas, persistencia, efectivo/tarjeta, detalles históricos, cierre y nuevo carrito, respeto de reservas, doble confirmación concurrente, competencia por la última unidad, rollback ante error de detalle y rechazo por cambio de precio/producto/categoría. La tabla `pago_virtual` permaneció intacta.

Chromium: añadir, cantidades, recargar, cancelar con botón/Escape, confirmar entrega, carrito vacío posterior, horarios del cliente y botón deshabilitado. Navegación detecta una cookie revocada y avanzar el reloj más de un minuto sin navegar no produce comprobaciones de sesión. Sin errores JavaScript ni desbordamiento horizontal a 390, 768 y 1280 píxeles. También se ejecutaron lint, build y la prueba existente de rutas.
