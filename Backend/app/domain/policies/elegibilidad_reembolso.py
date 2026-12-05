MOTIVO_VENCIMIENTO = 'Venció el límite de prórroga para recoger el pedido.'


def cancelado_pagado_por_prorroga(pedido):
    #verifica que el estado del pedido sea cancelado, no se haya entregado... Retorna True si todo se cumple
    return bool(pedido.estado_pedido == 'cancelado' and not pedido.entregado_en
        and pedido.cancelado_en and pedido.limite_prorroga #que esté canceñado, que tenga tiempo de prroroga
        and pedido.cancelado_en >= pedido.limite_prorroga #que la fecha de cancelación sea mayor a la de prorroga
        and pedido.motivo_cancelacion == MOTIVO_VENCIMIENTO #que el motivo sea el correcto
        and pedido.estado_pago in {'finalizado', 'reembolso pendiente'}) #y que el pago esté finalizado o en reembolso pendiente


def espera_devolucion(pedido):
    return bool(pedido.estado_pedido == 'cancelado' and pedido.cancelado_en and not pedido.entregado_en
                and (pedido.estado_pago == 'reembolso pendiente' or cancelado_pagado_por_prorroga(pedido)))


def validar_pedido_reembolsable(pedido, *, historico=False):
    #si el pedido ya está entregado y no está cancelado y el estado del pago es esta finalizado, devuelve true
    entregado = (pedido.entregado_en and not pedido.cancelado_en
        and pedido.estado_pedido in {'finalizado', 'mostrador'} and pedido.estado_pago == 'finalizado')

    #Si no fue entreado y no cumple con el criterio de la función anterior, marca error.
    if not (entregado or (historico and cancelado_pagado_por_prorroga(pedido))):
        raise ValueError('Solo puedes solicitar un reembolso para un pedido pagado y entregado.')
