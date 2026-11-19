// Este callback se ejecuta solo al pulsar Wallet; el backend sigue calculando el importe.
export async function crearPreferenciaWallet(confirmar, datos) {
  const intento = await confirmar({...datos, metodo:'virtual', usar_wallet:true});
  if (!intento?.preference_id || intento.pedido_id || ['cancelando','cancelado','revision'].includes(intento.estado)) {
    throw new Error('Consulta el estado de tu pago antes de continuar.');
  }
  return intento.preference_id;
}
