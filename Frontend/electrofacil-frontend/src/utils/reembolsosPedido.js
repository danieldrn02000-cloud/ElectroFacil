export function canceladoPorProrroga(pedido) {
  return Boolean(pedido.estado === 'cancelado' && !pedido.entregado_en
    && pedido.cancelado_en && pedido.limite_prorroga
    && Date.parse(pedido.cancelado_en) >= Date.parse(pedido.limite_prorroga)
    && pedido.motivo_cancelacion === 'Venció el límite de prórroga para recoger el pedido.');
}

export function canceladoPagadoPorProrroga(pedido) {
  return canceladoPorProrroga(pedido) && ['finalizado', 'reembolso pendiente'].includes(pedido.pago);
}

export function puedeSolicitarReembolso(pedido) {
  return Boolean((pedido.entregado_en && !pedido.cancelado_en
    && ['finalizado', 'mostrador'].includes(pedido.estado) && pedido.pago === 'finalizado')
    || canceladoPagadoPorProrroga(pedido));
}
