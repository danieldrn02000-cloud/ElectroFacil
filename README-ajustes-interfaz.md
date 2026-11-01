# Ajustes de interfaz según las capturas

- Topbar: marca tipográfica ElectroFacil, sin enlace ni acción de botón; Facil
  conserva el verde. Se mantienen los accesos y la búsqueda existentes.
- MiSesión: accesos alternados petróleo/verde y cierre de sesión rojo.
- Detalle de usuario del administrador: suspensión y baja claras, consultas
  petróleo/verde y cierre diferenciado, conservando la ficha y las sesiones.
- Categorías y productos: tarjetas alternadas petróleo/verde, iconos e imágenes
  sobre blanco. Se conserva el ancho uniforme de bordes de 2 px.
- Paneles: Pedidos e Inventario ocupan cada uno una fila completa. El resto de
  los accesos se organiza por parejas, con icono blanco y etiqueta alternada.
- Carrito: filas de productos petróleo, resumen blanco con textos oscuros y
  controles + y − cuadrados. Quitar utiliza rojo, como cancelar y eliminar.
- Añadir/Editar categoría: formulario centrado, guardar antes de cancelar y
  enlace a https://tablericons.com/ en otra pestaña para buscar SVG.
- Inventario: Añadir producto y Añadir categoría en filas completas; Ver historial
  y Ver informes comparten la fila inferior.

`styles/ajustes-interfaz.css` concentra los cambios y mantiene los estados de
espera y pulsación con contraste. El verde de las tarjetas se oscureció a #287e69
para conservar legible el texto blanco; el rojo de las acciones es #c92a32.
Los botones de riesgo deshabilitados conservan una apariencia diferenciada.

`Boton.jsx` identifica cancelar/eliminar/quitar para compartir el estilo de riesgo.
Los skeletons de categorías y productos conservan la alternancia de sus tarjetas.
No se añadieron bibliotecas ni cambios en el backend.

Se verificó en navegador el logo no interactivo, colores y orden de los accesos,
el enlace, el carrito y las dimensiones 390, 768 y 1280 px sin desbordamiento
horizontal. Lint y compilación correctos. No se requieren migraciones.
