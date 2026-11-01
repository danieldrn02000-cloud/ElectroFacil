# Movimiento de acceso y formato de registros

- Las imágenes grandes reales de Bienvenida, Acceso, Inicio de sesión y Registro
  flotan suavemente: suben 12 px y regresan en un ciclo de 8 segundos. La animación
  se limita a `.acceso-ilustracion > img`; no mueve los formularios ni los placeholders.
  La preferencia de movimiento reducido desactiva el efecto.
- En el detalle del pedido del personal, subtotal queda a la derecha y cada botón
  queda en el extremo inferior derecho del renglón. Los textos «Marcar Como Listo»
  y «Marcar Como Entregado» utilizan mayúscula inicial y fondo verde.
- Los listados de pagos/eventos, pedidos y reembolsos muestran la fecha sobre el
  recuadro petróleo, con datos blancos y acciones a la derecha. En móvil las acciones
  pasan debajo de los datos para conservar legibilidad.
- Se conservan IDs, estados, totales, acciones de QR, filtros y navegación existentes.
  Los reembolsos presentan también la hora de creación sin cambiar la fecha usada
  por el filtro. No se implementan escrituras de negocio pendientes en esta entrega.

## Archivos

`TarjetaConFecha.jsx` comparte la estructura entre `HistorialPagos` y
`ListaOperaciones`. `Lineas` admite una clase para ajustar los renglones del pedido
sin modificar la presentación de los demás detalles. `movimiento-y-registros.css`
centraliza el diseño y la animación CSS, sin dependencias nuevas.
Los skeletons de listas incluyen el espacio de la fecha exterior.

## Verificación

Se verificaron en navegador posición de subtotal/botones, color y texto de todas
las acciones del pedido, fechas exteriores, navegación y QR conservados, tamaños
390/768/1280 y desactivación del movimiento mediante `prefers-reduced-motion`.
Lint y build correctos. Sin cambios en backend ni migraciones.
