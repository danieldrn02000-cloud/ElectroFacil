# Solicitudes de reembolso del cliente

El cliente puede solicitar una revisión por un producto defectuoso de un pedido **entregado y pagado**, o la devolución de un producto de un pedido pagado **cancelado automáticamente al vencer la prórroga**. Se reutiliza `reembolso`: crear una solicitud no devuelve dinero, no modifica el pago y no mueve inventario. La aprobación/denegación por personal, los correos y el registro de devoluciones en efectivo están descritos en [Reembolsos del personal](README-reembolsos-personal.md); no se conecta ningún servicio de reembolso de Mercado Pago.

## Instalación y migración

Con el entorno virtual de Python activado, desde `Backend`:

```bash
python -m pip install -r requirements.txt
alembic upgrade head
```

`DATABASE_URL` debe apuntar a tu PostgreSQL. No se añaden variables `.env`. Se declaró `pydantic-settings`, que ya utiliza la configuración de Alembic pero faltaba en requirements; permite leer y validar la configuración existente. No hay nuevas librerías del frontend.

La migración `d264ea9054ab` crea `categorias_sin_garantia` con `id`, `nombre` y `categoria_id` (FK única a `categorias.id`). Añade a `reembolso` el pedido, la línea del pedido, el medio previsto de devolución y las fechas de cancelación/reembolso. `pago_id` admite nulo para pagos físicos: no se genera un pago virtual artificial.

La tabla de categorías sin garantía comienza vacía. No se deducen exclusiones de los nombres del catálogo. El personal puede administrar las exclusiones desde `/CategoriasSinGarantia`. También puedes registrarlas desde una herramienta de PostgreSQL, usando un ID real de tu catálogo, por ejemplo:

```sql
-- Sustituye 123 por la categoría que decidas excluir.
INSERT INTO categorias_sin_garantia (nombre, categoria_id)
SELECT nombre, id FROM categorias WHERE id = 123
ON CONFLICT (categoria_id) DO NOTHING;
```

El listado se consulta desde `/CategoriasSinGarantia`. El backend comprueba las exclusiones nuevamente al recibir la solicitud; ocultar un producto en pantalla no es la única validación.

## Reglas y navegación

- En `/DetallePedido/{id}`, un pedido entregado y pagado o cancelado por vencimiento con pago confirmado muestra **Solicitar reembolso** y oculta reprogramación, cancelación de pedido y cambio de pago.
- `/solicitarReembolso/{pedidoId}` permite seleccionar **una línea del pedido**, con toda su cantidad original. No hay devoluciones parciales por unidad en esta etapa. Para productos entregados se ocultan las categorías sin garantía, incluso si el producto ya no aparece en el catálogo activo; para pedidos vencidos sin entrega no se aplica esta exclusión.
- El modal pide motivo (10–2000 caracteres) y confirmación. El servidor calcula el importe con el precio y la cantidad históricos; no recibe importes ni estados del navegador.
- La solicitud comienza `pendiente`. Se evita otra pendiente/aprobada sobre la misma línea y se limita el importe comprometido al total original. Un UUID evita duplicaciones al reintentar el envío.
- `/solicitudRealizada/{id}` indica llevar los artículos, caja y empaque a la tienda y permite ver o cancelar la solicitud.
- `/MisReembolsos` y `/DetalleReembolso/{id}` muestran estados con color, fecha/hora, motivo, producto, importe y navegación al pedido/producto. Los enlaces funcionan al recargar.
- Solo el propietario con rol cliente puede crear/cancelar. Solo una solicitud `pendiente` puede cancelarse; repetir su cancelación es idempotente. Cancelar no cancela el pedido ni devuelve dinero. Después puede crear otra solicitud para esa línea.
- Toda solicitud nueva se devuelve en `efectivo`, aunque el pago original sea virtual. Se conserva `pago_id` para auditoría y no cambia la forma de pago original.

Los estados de solicitud son `pendiente`, `aprobado`, `denegado`, `cancelado`; la aprobación no implica que el dinero ya se haya devuelto. La fecha de reembolso solo aparece cuando existe un registro de devolución efectiva.

## Compatibilidad y acceso

La migración conserva el estado anterior en `estado_legacy`: `solicitado` pasa a `pendiente`, `rechazado` a `denegado`, y los estados que ya habían pasado aceptación (`aceptado`, `procesando`, `completado`, `requiere_revision`) pasan a `aprobado`. Esto representa la decisión, no confirma la ejecución del dinero. Conserva los campos del proveedor y recupera el pedido desde el pago virtual original. Solo un registro antes `completado` recibe `reembolsado_en` desde su fecha registrada en MP.

Las solicitudes antiguas sin producto individual se muestran como históricas, sin atribuirlas a todos los artículos del pedido. La reversión de la migración se bloquea si existen solicitudes/exclusiones nuevas, para evitar borrarlas por accidente.

El CRUD antiguo `/reembolso` queda de lectura para personal y sin escrituras: sus acciones anteriores permitían proporcionar importe, identidad del revisor y estado sin las nuevas validaciones. El cliente consulta exclusivamente sus solicitudes mediante `/lecturas/reembolsos`; crea y cancela con `POST /mis-reembolsos` y `POST /mis-reembolsos/{id}/cancelar`. El personal decide mediante `/reembolsos-personal/{id}/decision`, con permisos, motivo de rechazo y confirmación explícita del efectivo; consulta [el módulo del personal](README-reembolsos-personal.md).

## Validación

Desde `Backend`:

```bash
DATABASE_URL=sqlite:// python -m unittest discover -s tests
```

Desde `Frontend/electrofacil-frontend`:

```bash
npm run lint
node --test --test-isolation=none tests/*.test.js
npm run build
```

Las pruebas de backend usan datos ficticios y transacciones SQLite (sin simular bloqueos PostgreSQL); comprueban propiedad, exclusiones, importes, pago físico/virtual, idempotencia y cancelación. Las pruebas del frontend comprueban rutas y proyección de solicitudes físicas/históricas. También se verificó el flujo en Chromium con respuestas API simuladas. Se generó el SQL de la migración para PostgreSQL sin ejecutarlo: no se modificó tu base de datos ni tu `.env` durante el desarrollo. Es necesario ejecutar la migración en tu entorno antes de usar el módulo.


## Política actual: efectivo y pedidos vencidos

Ejecuta `alembic upgrade head` antes de iniciar el backend. La revisión `f7b329d016ef` convierte las solicitudes en línea pendientes o aprobadas sin devolución registrada a efectivo. Mantiene su código, o genera uno si falta, y encola instrucciones actualizadas para las solicitudes aprobadas. Las devoluciones históricas ya finalizadas o con una referencia de devolución del proveedor se conservan sin volver a habilitar su cobro.

En DetallePedido aparece **Solicitar reembolso** si el pedido pagado fue cancelado al vencer su límite de prórroga. La solicitud mantiene una línea por operación y el límite del saldo de la compra. Las categorías sin garantía no excluyen este caso, porque el cliente no recibió los productos. Para productos entregados se conserva la política de garantía. Una cancelación voluntaria o un pedido sin pagar no se habilitan por esta regla.

Todos los reembolsos nuevos se entregan en efectivo en mostrador, después de aprobar la solicitud y validar su código. No se llama a Mercado Pago para devolver dinero.
