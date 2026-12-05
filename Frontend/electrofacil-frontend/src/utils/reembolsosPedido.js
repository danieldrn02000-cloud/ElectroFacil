export function puedeSolicitarReembolso(pedido) {
  return Boolean(pedido.entregado_en && !pedido.cancelado_en
    && ["finalizado", "mostrador"].includes(pedido.estado) && pedido.pago === "finalizado");
}
