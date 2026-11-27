// Etiquetas visibles y colores estables por tipo de movimiento.
const nombres = {
  venta_mostrador: "Venta en mostrador",
  reserva_pedido: "Reserva de pedido",
  reserva_checkout: "Reserva durante el pago",
  entrega_pedido: "Entrega de pedido",
  liberacion_cancelacion: "Liberación por cancelación",
  liberacion_vencimiento: "Liberación por vencimiento",
  liberacion_checkout: "Liberación de la reserva de pago",
  abastecimiento: "Abastecimiento",
  retiro: "Retiro de inventario",
  ajuste_stock: "Ajuste de stock",
};

export const descripcionesMovimiento = {
  abastecimiento: "Aumenta la cantidad física al entrar productos a la tienda.",
  retiro: "Reduce la cantidad física al retirar productos del inventario.",
  ajuste_stock: "Corrige la cantidad registrada de un producto.",
  venta_mostrador: "Reduce la cantidad física al entregar una venta registrada en mostrador.",
  reserva_pedido: "Aparta unidades para un pedido. La cantidad física se conserva hasta la entrega.",
  reserva_checkout: "Aparta unidades mientras se confirma el pago en línea.",
  entrega_pedido: "Descuenta las unidades entregadas de la cantidad física y de la reservada.",
  liberacion_cancelacion: "Devuelve las unidades reservadas al inventario disponible cuando se cancela un pedido.",
  liberacion_vencimiento: "Devuelve las unidades reservadas al inventario disponible al vencer el plazo de recolección.",
  liberacion_checkout: "Devuelve las unidades apartadas al inventario disponible cuando se libera un intento de pago.",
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
