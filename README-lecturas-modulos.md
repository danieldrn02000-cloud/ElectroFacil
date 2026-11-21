# Lecturas reales de los módulos

## Alcance y comportamiento

Se conectan productos, carrito activo e items, movimientos de inventario, sesiones,
pedidos y detalles, historial de pedidos, notificaciones, pagos y eventos de pago.
También se conectan usuarios, reembolsos e informes para que las interfaces y
filtros existentes del personal trabajen con registros reales. Las categorías
conservan su consulta existente.

Las pantallas mantienen su distribución. Se añaden historiales de sesiones en
Mi sesión y Detalle de usuario, y el historial del pedido en su detalle. Las
listas largas admiten desplazamiento vertical y horizontal cuando es necesario;
sus regiones tienen nombre accesible y pueden recibir foco con el teclado.
Los filtros, encabezados y resumen del carrito quedan fuera de la lista desplazable.

Solo se conectan GET. Los botones de alta, cambios de cantidades, eliminación,
entrega, cobro, reembolso, suspensión y reintento de notificaciones siguen con
su aviso de operación pendiente. Los GET no crean carritos, pedidos ni pagos.

## Backend y arquitectura

- `domain/ports/lecturas_repository.py`: contrato de lecturas públicas con
  paginación e identidad, sin SQLAlchemy ni FastAPI.
- `application/use_cases/consultas/ListarDatos.py`: autoriza los recursos por rol
  y valida la paginación antes de delegar en el puerto.
- `adapters/outbound/consultas/postgres_lecturas_repository.py`: traduce cada
  recurso de una lista cerrada a su consulta SQLAlchemy. Aplica propiedad antes
  de paginar y serializa columnas públicas, sin relaciones ORM accidentales.
- `adapters/inbound/api/routes/lecturas_router.py`: adapta GET a ese caso de uso,
  usando la dependencia de autenticación existente. Se incluye desde `main.py`.

El nuevo endpoint es:

```text
GET /lecturas/{recurso}?limite=100&desplazamiento=0
```

Recursos admitidos: `productos`, `carritos`, `items`, `pedidos`, `detalles`,
`historial_pedidos`, `pagos`, `eventos_pago`, `movimientos`, `sesiones`,
`notificaciones`, `usuarios`, `franjas`, `reembolsos` e `informes`.

Los historiales de inventario y reembolsos se ordenan por `creado_en` descendente;
los eventos de pago, por `registrado_en` descendente. El ID descendente desempata
fechas iguales. El orden se aplica en SQL antes de paginar, tanto en las lecturas
de la interfaz como en los repositorios específicos, para mostrar primero los
registros más recientes aunque sus identificadores no sigan la cronología.
Inventario muestra también hora y minuto, manteniendo el filtro por día.

La identidad procede de la cookie, no de un número de usuario enviado por el
navegador. Un cliente solo recibe sus pedidos, detalles, historial, pagos,
reembolsos, sesiones, notificaciones y carrito. Sus productos de catálogo son los
activos. Personal puede consultar los pedidos y módulos operativos; la lectura
de usuarios y de sesiones de otros usuarios corresponde a administrador. El
carrito del personal también es el de su propia identidad. Un acceso sin sesión
responde 401; un recurso sin permiso responde 403, sin cerrar la sesión válida.

Estas reglas se aplican a las nuevas lecturas usadas por la interfaz. No se
reescribe la autorización de todos los endpoints CRUD heredados ni se habilitan
sus mutaciones desde el frontend. Deben revisar sus permisos de rol y propiedad
antes de habilitar esas operaciones en producción.

## Carrito y relaciones

Se conserva la restricción existente `uq_carritos_uno_activo_por_usuario`:
permite un solo carrito con `estado=true` para cada usuario. Se conservan los
inactivos, según la decisión confirmada. La consulta de items une el carrito,
la identidad y el producto, por lo que no mezcla items históricos o de otro
usuario. Solo muestra items activos del carrito activo.

Si no existe carrito activo, la pantalla informa que está vacío; no se crea uno
como efecto secundario de un GET. Los precios del carrito proceden de los
productos actuales. Los detalles de pedidos, en cambio, conservan
`nombre_producto` y `precio_unitario` históricos y calculan su subtotal con esos
valores, no con el precio actual del catálogo.

## Frontend y archivos

- `services/lecturas.js`: transporte paginado reutilizable con cancelación,
  cookies y errores del cliente HTTP existente. Recorre páginas de 100 registros
  hasta recibir una página incompleta.
- `services/catalogo.js`, `pedidos.js`, `pagos.js`, `miscelaneos.js` y las lecturas
  añadidas a `usuarios.js`: operaciones GET separadas por módulo.
- `app/consultasPagina.js`: indica qué recursos requiere cada página. No descarga
  todos los módulos al iniciar sesión; un enlace directo carga lo necesario para
  resolver su selección.
- `hooks/useDatosPagina.js`: coordina consultas independientes en paralelo,
  cancela al cambiar de pantalla y distingue carga, error y colección vacía.
  Su respuesta se asocia a la sesión, recursos y número de reintento para evitar
  presentar datos de otra identidad o consulta.
- `adaptadores/datosInterfaz.js`: transforma campos de la API a los nombres de
  presentación existentes: `imagen_url` a `imagen`, `importe` a `total`, etc.
  Agrupa detalles e historial por pedido y relaciona eventos con sus pagos.
- `componentes/EstadoDatos.jsx`: muestra carga de datos y errores con reintento;
  no añade una pantalla de comprobación de sesión.
- `componentes/ListaSesiones.jsx` e `HistorialPedido.jsx`: presentan los nuevos
  historiales sin tokens ni acciones de escritura.
- `App.jsx`: entrega esas proyecciones a las vistas. Se elimina
  `app/modulosPendientes.js`, porque ya no es la fuente de las listas.
- Las páginas con filtros y `styles/interfaces.css` se ajustan para los estados
  reales y el desplazamiento, conservando el resto de sus controles.

## Filtros y datos no disponibles

Los filtros visibles se aplican en el frontend sobre todas las páginas ya
recuperadas: no filtran solo los primeros 100 registros. Fechas de pedidos,
movimientos e informes se convierten a YYYY-MM-DD usando la misma zona horaria
del navegador que se usa para presentar sus fechas.

Pedidos admite `pendiente`, `listo`, `prorroga`, `finalizado` y `cancelado`, además
de fecha y franja real. Reembolsos usa los valores de `estado_solicitud` del modelo,
en lugar de opciones que nunca coincidían con la base. Los tipos de movimiento
se obtienen de los registros, y usuarios conserva su filtro de estado. Informes
conserva tipo, fecha de creación y límites de periodo. Para conjuntos muy grandes
se puede trasladar esta búsqueda al servidor; actualmente se prioriza que los
filtros operen sobre la colección completa sin truncarla silenciosamente.

No se fabrican campos que la base no guarda: el movimiento contiene deltas,
pero no stock anterior/posterior de ese instante. Esos valores se muestran como
no disponibles. El producto tampoco tiene un campo `valor` independiente. El
reembolso se asocia al pago; no hay una tabla de detalles de reembolso que permita
atribuir importes reembolsados a productos individuales. No se inventan esas líneas.
Para mostrar el PDF, `informes.archivo` debe contener una URL utilizable por el
navegador, igual que requería la interfaz previa.

## Revisión y puesta en marcha

No se añaden librerías ni migraciones. Reinicia el backend y Vite con tu base
configurada. En Swagger puedes iniciar sesión y consultar `/lecturas/productos`,
`/lecturas/carritos` e `/lecturas/items`, por ejemplo, usando la cookie del mismo
navegador. Las pantallas mantienen la redirección a Bienvenida ante un 401.

La revisión usa FastAPI, PostgreSQL aislado y Chromium: más de 100 productos,
dos clientes distintos, personal, carrito activo e inactivo, varios items,
pedidos con precios históricos, pagos, eventos, sesiones y notificaciones.
Se verifican aislamiento, filtros, desplazamiento, URL directa, recarga,
reintento y cancelación. Los datos de revisión no forman parte del repositorio
ni se insertan en la base del usuario.

Conceptos usados: `Promise.all` espera varias peticiones independientes; `Map`
relaciona registros por ID; los JOIN de SQLAlchemy restringen relaciones antes
de devolverlas. Todos son mecanismos ya disponibles: no se instala un gestor
de estado, un router ni otra biblioteca para estas lecturas.

## Historial unificado de pagos

`GET /lecturas/pagos_fisicos` obtiene cobros ya confirmados de `ordenes_pedido`: exige fecha de entrega, pago confirmado y método `pago fisico con efectivo` o `pago fisico con tarjeta`. Devuelve el importe, el ID del pedido, la fecha real de cobro y el método. Incluye ventas directas y pedidos programados pagados al recoger, incluso anteriores a esta modificación. Una selección pendiente de pago en mostrador no aparece como un cobro. Las devoluciones posteriores conservan el cobro original en el historial.

No crea registros artificiales en `pago_virtual` o `evento_pago` ni requiere una migración. Un cliente solo puede consultar pagos físicos de sus pedidos; trabajador y administrador pueden consultar los cobros de la tienda. Las ventas directas realizadas desde la sesión del personal no se atribuyen a una cuenta de cliente que no esté vinculada al pedido.

Mis pagos y el historial del personal cargan esta lectura junto con sus pagos o eventos de Mercado Pago. Las tarjetas muestran el método, el importe con dos decimales, el estado, la fecha y el enlace al pedido. Para el efectivo y la tarjeta física la referencia del cobro es el pedido, porque no existe un ID de pago de Mercado Pago. Las claves visuales distinguen ambos orígenes aunque sus IDs numéricos coincidan.

Los filtros de fecha y método se combinan, permiten limpiar la selección y conservan el orden de más reciente a más antiguo. El método puede ser Mercado Pago, todos los cobros de mostrador, efectivo o tarjeta física. La fecha se filtra en `America/Mexico_City`, igual que la fecha mostrada. La lectura recorre todas las páginas antes de aplicar los filtros; no limita la búsqueda a los primeros cien registros. Los eventos pendientes y rechazados de Mercado Pago siguen disponibles en el historial del personal.
