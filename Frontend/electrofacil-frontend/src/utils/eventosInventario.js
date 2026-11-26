// Etiquetas visibles y colores estables por tipo de movimiento.
const nombres = {
  venta_mostrador: "Venta en mostrador",
  reserva_pedido: "Reserva de pedido",
  entrega_pedido: "Entrega de pedido",
  liberacion_cancelacion: "Liberación por cancelación",
  liberacion_vencimiento: "Liberación por vencimiento",
  abastecimiento: "Abastecimiento",
  ajuste_stock: "Ajuste de stock",
};
export const nombreEvento = (tipo = "") =>
  nombres[tipo] ??
  tipo.charAt(0).toUpperCase() + tipo.slice(1).replaceAll("_", " ");
export const colorEvento = (tipo = "") =>
  /cancel|vencimiento/.test(tipo)
    ? "evento-rojo"
    : /reserva/.test(tipo)
      ? "evento-naranja"
      : "evento-verde";
