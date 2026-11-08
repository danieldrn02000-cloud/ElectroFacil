# Disponibilidad, confirmación de contraseñas y filtros

## Estado del producto

`productos.estado` es una columna generada y almacenada por PostgreSQL. El motor la calcula al modificar `stock_disponible` o `stock_referencia`, por lo que reservas, liberaciones, ventas y abastecimientos no dejan un estado antiguo. No se escribe desde formularios ni desde la API.

| Existencias disponibles | Estado |
| --- | --- |
| Cero | `agotado` |
| Positivas y menores que la referencia | `escaso` |
| Iguales o mayores que la referencia | `disponible` |

Se conserva la igualdad como disponible: el umbral existente bloquea únicamente cuando las existencias bajan de la referencia. `activo` sigue controlando la publicación administrativa del producto; no se sustituye por este estado comercial.

Los clientes solo pueden añadir o aumentar cantidades de productos disponibles. El personal puede vender existencias escasas en mostrador; ningún rol puede añadir un producto agotado. Las restricciones se validan en el servidor, además de deshabilitar los controles correspondientes.

Antes de confirmar un pedido programado se bloquean sus productos y se vuelve a comprobar su disponibilidad. Si alguno está escaso o agotado, la API responde HTTP 409 con `detail.mensaje`, `detail.productos` y `detail.tono`, sin crear pedidos parciales ni consumir reservas o cupos. La interfaz muestra los nombres y estados, y vuelve a cargar el carrito para que pueda corregirse. Los avisos son amarillos para escasez y rojos cuando hay productos agotados.

El detalle muestra estado coloreado y aviso al entrar; las tarjetas de categoría muestran **Estado pedido**. El catálogo vuelve a consultarse al navegar entre sus pantallas para evitar reutilizar existencias antiguas.

## Confirmación de contraseña

Cambiar y restablecer contraseña requieren `nueva` y `confirmar`; cambiar requiere además `actual`. La coincidencia se comprueba antes de enviar el formulario y nuevamente en la API. Una diferencia devuelve HTTP 400 sin cambiar la contraseña ni consumir la autorización de recuperación. Se mantienen la comprobación de contraseña actual y la autorización mediante código del flujo existente.

Los campos usan `SecretStr`; los errores de validación de estas dos rutas no devuelven los valores recibidos. La recuperación conserva el inicio de sesión automático después de restablecer la contraseña correctamente.

## Filtro de usuarios

La lista de administración permite filtrar por cliente, trabajador, administrador o todos. Se combina con el filtro de estado existente; cambiar de rol no elimina la selección de estado.

## Migración e instalación

Nueva revisión `d94ab761c032`, posterior a `c83d920ea614`. Añade y calcula `productos.estado` también para los registros existentes. Desde `Backend`, con el entorno virtual activo y una base gestionada por Alembic:

```powershell
alembic current
alembic upgrade head
```

No se requieren bibliotecas nuevas ni cambios en `.env`. Esta revisión espera que la columna aún no exista físicamente; si fue añadida manualmente a la base, hay que contrastar su definición antes de aplicar la migración. El cambio del modelo por sí solo no crea columnas en una base existente.

## Verificación

Se comprobó la migración de ida y vuelta en PostgreSQL aislado. Pruebas por API: estados calculados al reservar, liberar y abastecer; igualdad con la referencia; restricciones por rol; rechazo conjunto y atómico de productos que cambian antes del checkout; confirmación de contraseña y actualización real del hash. Chromium: filtros combinados, avisos, botones y contraseñas con inicio de sesión tras recuperación, sin errores JavaScript ni desbordamiento a 390/768/1280 px.

La recuperación inicial de franjas y las revisiones periódicas se explican en `README-pedidos-programados-y-avisos.md`.
