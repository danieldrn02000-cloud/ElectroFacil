# Abastecimiento y referencia manual

Inventario incorpora NUEVO ABASTECIMIENTO, NUEVA CATEGORÍA, NUEVO PRODUCTO, VER HISTORIAL y VER INFORMES. El primero ocupa la fila completa. Los textos del panel del personal quedan centrados y en mayúsculas, conservando sus iconos.

`NuevoAbastecimiento.jsx` permite seleccionar categoría activa y, después, uno de sus productos activos. Un cambio de categoría limpia la selección de producto. Muestra el stock físico actual y el resultante; admite enteros positivos para entradas y negativos para retiros. El campo de referencia carga el umbral actual y no sigue los cambios del movimiento.

La operación `POST /inventario/abastecimientos` requiere personal autenticado y recibe `producto_id`, `delta` distinto de cero, `clave_operacion` UUID y, solo si se modifica explícitamente, `stock_referencia`. El backend bloquea usuario y producto, comprueba permisos y reservas, y actualiza producto e historial de movimientos en la misma transacción. No permite stock negativo ni retirar unidades reservadas. Un reintento con la misma clave y datos devuelve el movimiento anterior; reutilizar la clave con otros datos se rechaza. Cancelar no registra nada.

## Referencia y porcentaje

- La referencia se guarda en unidades enteras no negativas. En el alta se propone `floor(stock_fisico × 15 / 100)`; el personal puede sustituirla.
- Durante el borrador de un alta, la propuesta sigue el stock hasta que el personal edita la referencia. En edición de un producto existente se conserva desde el principio.
- Una referencia nueva o modificada debe ser menor al stock físico resultante. Si el producto inicia sin existencias, ambos valores son cero.
- Ventas, abastecimientos y retiros posteriores conservan la referencia. Puede quedar por encima del físico al bajar existencias: eso no rebaja automáticamente el umbral.
- El porcentaje es de solo lectura: `referencia × 100 / físico`, con dos decimales. Puede superar el 100% si el stock cae por debajo del umbral; con físico cero se representa como 0 para evitar división por cero.
- La condición prevista para bloquear nuevos pedidos de clientes es `stock_disponible < stock_referencia`; la igualdad no está por debajo. El flujo de pedidos programados comprueba `stock_disponible >= stock_referencia` antes de admitir un nuevo pedido; la cantidad solicitada tampoco puede superar las existencias disponibles. Véase `README-pedidos-programados-y-avisos.md`.

El backend calcula el porcentaje y rechaza su edición directa mediante los DTO. La edición del formulario omite la referencia si no cambió, de modo que guardar otros campos no la sobrescriba accidentalmente. El botón Añadir producto ocupa todo el ancho de la columna derecha; Cancelar queda debajo, centrado y más pequeño.

## Migración

Revisión `f82ac7069d14`, posterior a `e42b0c916ad8`:

- Convierte `productos.stock_referencia` de NUMERIC(5,2) a INTEGER. Las referencias antiguas fraccionarias se redondean hacia abajo, sin calcular un nuevo umbral desde las existencias actuales.
- Amplía el porcentaje a NUMERIC(14,2), elimina su límite de 100 y lo recalcula como dato informativo.
- El downgrade se detiene si hay valores incompatibles con el esquema anterior. No reconstruye las fracciones antiguas redondeadas.

Para una base ya gestionada por Alembic, con el entorno virtual activo y su conexión configurada:

```bash
cd Backend
alembic current
alembic upgrade head
```

La migración se probó en PostgreSQL aislado; no se aplicó a tu base externa ni se cambió `.env`. Si la base tiene tablas pero no usa Alembic, primero hay que contrastar el esquema antes de decidir su revisión inicial. No se necesita ninguna biblioteca nueva.

## Verificación

Lint, build y prueba existente de rutas. PostgreSQL: migración upgrade/downgrade/upgrade, propuesta inicial redondeada, edición manual, entradas/retiros, reservas, dos movimientos concurrentes, reintentos idempotentes, rollback ante fallo del historial y venta que conserva la referencia. API: cliente sin permisos, movimiento cero y rechazo de porcentaje editable. Chromium: navegación, selectores dependientes, persistencia del movimiento, alta de producto con referencia manual, porcentaje informativo, panel centrado y pantallas a 390/768/1280 píxeles sin errores JavaScript ni desbordamiento horizontal.
