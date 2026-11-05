import { marcarDetalleListo, marcarPedidoListo, entregarPedido } from "../services/pedidos.js";
export const esAccionPedidos = (nombre) => ["pedido-listo", "detalle-listo", "entregar-pedido"].includes(nombre);

export function useAccionesPedidos({ actualizarCatalogo, aviso }) {
  return async (nombre, datos) => {
    let resultado;
    if (nombre === "detalle-listo") resultado = await marcarDetalleListo(datos.pedido.id, datos.detalle.id);
    else if (nombre === "pedido-listo") resultado = await marcarPedidoListo(datos.id);
    else resultado = await entregarPedido(datos.pedido.id, datos.metodo);
    actualizarCatalogo();
    aviso(nombre === "entregar-pedido" ? "Pedido entregado y pago físico registrado." : "Preparación actualizada.");
    return resultado;
  };
}
