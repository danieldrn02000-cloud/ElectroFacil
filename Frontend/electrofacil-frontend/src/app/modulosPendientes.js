// Contratos vacíos para las interfaces cuyos servicios todavía no se han conectado.
// No hay registros, generadores, estado mutable ni datos de respaldo.
const VACIO = Object.freeze([]);

export const MODULOS_PENDIENTES = Object.freeze({
  productos: VACIO,
  pedidos: VACIO,
  reembolsos: VACIO,
  usuarios: VACIO,
  movimientos: VACIO,
  items: VACIO,
  pagos: VACIO,
  eventosPago: VACIO,
  notificaciones: VACIO,
});
