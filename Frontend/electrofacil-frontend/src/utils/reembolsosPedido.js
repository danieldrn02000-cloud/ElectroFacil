export function canceladoPagadoPorProrroga(pedido) {
  return Boolean(pedido.estado === 'cancelado' && !pedido.entregado_en
    && pedido.cancelado_en && pedido.limite_prorroga
    && Date.parse(pedido.cancelado_en) >= Date.parse(pedido.limite_prorroga)
    && pedido.motivo_cancelacion === 'Venció el límite de prórroga para recoger el pedido.'
    && ['finalizado', 'reembolso pendiente'].includes(pedido.pago));
}

export function puedeSolicitarReembolso(pedido) {
  return Boolean((pedido.entregado_en && !pedido.cancelado_en
    && ['finalizado', 'mostrador'].includes(pedido.estado) && pedido.pago === 'finalizado')
    || canceladoPagadoPorProrroga(pedido));
}
