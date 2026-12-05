import { marcarDetalleListo, marcarPedidoListo, entregarPedido, cancelarPedido, reprogramarPedido, finalizarDevolucion } from "../services/pedidos.js";
export const esAccionPedidos = (nombre) => ["pedido-listo", "detalle-listo", "entregar-pedido", "cancelar-pedido", "reprogramar-pedido", "finalizar-devolucion"].includes(nombre);

export function useAccionesPedidos({ actualizarPedidos, aviso, navegar }) {
  return async (nombre, datos) => {
    let resultado;
    if (nombre === "detalle-listo") resultado = await marcarDetalleListo(datos.pedido.id, datos.detalle.id);
    else if (nombre === "pedido-listo") resultado = await marcarPedidoListo(datos.id);
    else if (nombre === "cancelar-pedido") resultado = await cancelarPedido(datos.id);
    else if (nombre === "reprogramar-pedido") resultado = await reprogramarPedido(datos.pedido.id, datos.fecha_programada);
    else if (nombre === "finalizar-devolucion") resultado = await finalizarDevolucion(datos.pedido.id, datos.codigo);
    else resultado = await entregarPedido(datos.pedido.id, datos);
    // Mantener el botón ocupado hasta recibir el nuevo estado, sin recargar las categorías.
    try { await actualizarPedidos(); }
    catch { throw new Error("El cambio se guardó, pero no se pudo actualizar la vista. Reintenta la actualización de datos."); }
    if (["entregar-pedido", "reprogramar-pedido"].includes(nombre)) navegar("DetallePedido", datos.pedido, true);
    // La cancelación ya tiene un aviso durable en el canal de pedidos.
    if (nombre === "finalizar-devolucion") aviso("Devolución en efectivo registrada.");
    else if (nombre !== "cancelar-pedido") {
      aviso(nombre === "entregar-pedido" ? "Pedido entregado y pago físico registrado."
        : nombre === "reprogramar-pedido" ? `Pedido ${datos.pedido.id} reprogramado.` : "Preparación actualizada.");
    }
    return resultado;
  };
}
