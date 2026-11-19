MOTIVO_VENCIMIENTO = 'Venció el límite de prórroga para recoger el pedido.'


def cancelado_pagado_por_prorroga(pedido):
    return bool(pedido.estado_pedido == 'cancelado' and not pedido.entregado_en
        and pedido.cancelado_en and pedido.limite_prorroga
        and pedido.cancelado_en >= pedido.limite_prorroga
        and pedido.motivo_cancelacion == MOTIVO_VENCIMIENTO
        and pedido.estado_pago in {'finalizado', 'reembolso pendiente'})


def validar_pedido_reembolsable(pedido):
    entregado = (pedido.entregado_en and not pedido.cancelado_en
        and pedido.estado_pedido in {'finalizado', 'mostrador'} and pedido.estado_pago == 'finalizado')
    if not entregado and not cancelado_pagado_por_prorroga(pedido):
        raise ValueError('El pedido debe estar pagado y entregado, o cancelado al vencer su prórroga.')
