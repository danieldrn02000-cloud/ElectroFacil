# Iconos estáticos de los paneles

Coloca aquí los SVG que exportes de Tabler Icons, con estos nombres:

- iconoPedidos.svg
- iconoInventario.svg
- iconoReembolsos.svg
- iconoAdministrarUsuarios.svg
- iconoPagos.svg
- iconoHistorialDeNotificaciones.svg
- iconoVerCategorias.svg
- iconoVerHistorialDeSugerencias.svg

También se aceptan los alias iconoUsuarios.svg, iconoNotificaciones.svg,
iconoHistorialNotificaciones.svg, iconoCategorias.svg e iconoSugerencias.svg.

Se referencian mediante app/recursosVisuales.js. No se necesita instalar React Tabler Icons cuando se utilizan archivos SVG exportados. Sin archivo se reserva el espacio del icono y se conserva el texto del botón.

Estos recursos de interfaz son diferentes de los iconos de categorías cargados por personal, que se guardan en Backend/media/iconos y se referencian desde PostgreSQL.
