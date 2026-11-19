# Aprobar autoriza el cobro en efectivo; la entrega se confirma después con el código.
def contenido_correo_reembolso(solicitud):
    asunto = f'Solicitud de reembolso #{solicitud.id}: {solicitud.estado_solicitud}'
    if solicitud.estado_solicitud == 'denegado':
        texto = f'Tu solicitud de reembolso #{solicitud.id} del pedido #{solicitud.pedido_id} fue denegada.\nMotivo: {solicitud.observacion_revision}'
    else:
        texto = (f'Tu solicitud de reembolso #{solicitud.id} del pedido #{solicitud.pedido_id} fue aprobada por ${solicitud.importe:.2f} MXN. '
                 f'Pasa a mostrador y muestra tu código de reembolso de seis dígitos para recibir el dinero en efectivo.\n'
                 f'Código de reembolso: {solicitud.codigo}\n'
                 'Si ya recibiste tu devolución, no necesitas realizar otra gestión.')
    return asunto, texto
