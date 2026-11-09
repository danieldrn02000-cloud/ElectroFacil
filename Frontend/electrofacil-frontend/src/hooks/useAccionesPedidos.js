import { marcarDetalleListo, marcarPedidoListo, entregarPedido } from "../services/pedidos.js";
export const esAccionPedidos = (nombre) => ["pedido-listo", "detalle-listo", "entregar-pedido"].includes(nombre);

export function useAccionesPedidos({ actualizarPedidos, aviso, navegar }) {
  return async (nombre, datos) => {
    let resultado;
    if (nombre === "detalle-listo") resultado = await marcarDetalleListo(datos.pedido.id, datos.detalle.id);
    else if (nombre === "pedido-listo") resultado = await marcarPedidoListo(datos.id);
    else resultado = await entregarPedido(datos.pedido.id, datos);
    // Mantener el botón ocupado hasta recibir el nuevo estado, sin recargar las categorías.
    try { await actualizarPedidos(); }
    catch { throw new Error("El cambio se guardó, pero no se pudo actualizar la vista. Reintenta la actualización de datos."); }
    if (nombre === "entregar-pedido") navegar("DetallePedido", datos.pedido, true);
    aviso(nombre === "entregar-pedido" ? "Pedido entregado y pago físico registrado." : "Preparación actualizada.");
    return resultado;
  };
}
