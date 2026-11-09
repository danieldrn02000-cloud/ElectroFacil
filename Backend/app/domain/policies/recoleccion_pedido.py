# Solo un pedido preparado y dentro del plazo puede autorizar una entrega.
#corrobora que la recoleccion esté vigente
def recoleccion_vigente(pedido, ahora):
    preparado = pedido.estado_pedido == 'listo' or (pedido.estado_pedido == 'prorroga' and pedido.listo_en)
    return bool(pedido.fecha_programada and preparado
        and not pedido.entregado_en and not pedido.cancelado_en
        and (not pedido.limite_prorroga or ahora < pedido.limite_prorroga))


# El límite se persiste por pedido para coordinar todos los procesos del servidor.
class IntentosRecoleccionExcedidos(ValueError):
    def __init__(self, hasta):
        self.hasta = hasta
        super().__init__('Demasiados intentos de identificación. Espera cinco minutos antes de volver a intentar.')
