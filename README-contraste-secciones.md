# Contraste de las secciones

La actualización usa las capturas adjuntas: fondo de página claro, tarjetas de
datos petróleo `#223f50` y texto blanco. Los controles e imágenes mantienen una
superficie clara con texto negro. Todos los bordes conservan sus **2 px**.

## Vistas afectadas

- Ver categorías: tarjetas petróleo sin colores alternados; icono sobre blanco.
- Panel de trabajador y administrador: icono en una celda blanca separada y texto
  blanco sobre una celda petróleo, conservando el botón completo como área de clic.
- Productos y detalle: tarjetas/ficha oscuras con imágenes sobre blanco y botón
  de documento técnico legible. El botón principal conserva su color de acción.
- Pedidos, reembolsos y sus renglones: fondo petróleo, texto blanco y controles claros.
- Carrito: filas y resumen oscuros, controles de cantidad/pago/fecha legibles.
- MiSesión y detalle de usuario: ficha y accesos oscuros; cierre/baja/suspensión
  conservan una variante clara y texto negro para distinguir acciones de riesgo.
- Pagos, eventos, notificaciones, historial y sugerencias: tarjetas oscuras y texto blanco.

La regla se aplica a componentes compartidos, por lo que se conserva en las vistas
correspondientes del trabajador y administrador. Títulos y filtros fuera de las
tarjetas siguen con texto negro sobre el fondo claro.

## Detalle de pedido del personal

El título se coloca sobre las dos columnas. Fechas a la izquierda; estado del
pedido, pago, método y acción general a la derecha. Todos los renglones presentan
«Marcar como listo», en lugar de mostrar solicitudes de reembolso después del
primer producto. La acción emitida es `detalle-listo` para cada renglón.
Se conserva el estado de integración de esas operaciones: este cambio de interfaz
no implementa todavía sus escrituras de negocio pendientes.

## Archivos

- `styles/secciones-petroleo.css`: contraste, iconos, estados de botones y skeletons.
- `PanelOperaciones.jsx`, `Principal.jsx` y `SideBar.jsx`: zonas de icono y texto.
- `DetallePedido.jsx`: distribución del personal y acciones por renglón.
- `SkeletonPagina.jsx`: categorías con icono y etiqueta; tarjetas en tonos acordes
  a su contenido final. Los spinners y la preferencia de movimiento reducido se conservan.

La entrega incluye también los [skeletons y spinners](README-indicadores-carga.md)
preparados en la solicitud anterior. No requiere bibliotecas nuevas ni migraciones.

Se revisó en navegador el contraste de textos, controles e iconos, los dos renglones
del pedido y su acción, y anchos 390, 768 y 1280 px. Lint y build correctos.
