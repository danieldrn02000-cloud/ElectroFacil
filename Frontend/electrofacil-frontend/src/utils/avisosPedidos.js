// Convertir el resumen durable a mensajes ordenados; al volver, los pedidos nuevos se agrupan una vez.
export function mensajesPedidos(dato, desde, cliente) {
  if (!dato.hay_nuevos) return [];
  if (cliente) return dato.hasta_evento > desde
    ? [{ id: `cliente-listo:${dato.hasta_evento}`, texto: "TU PEDIDO ESTA LISTO!", clase: "aviso-pedidos", grupo: "pedido-listo" }] : [];
  if (!Array.isArray(dato.avisos)) return dato.hasta_evento > desde
    ? [{ id: `pedidos-resumen:${dato.hasta_evento}`, texto: dato.tipo === "nuevo" ? "HAY UN NUEVO PEDIDO" : "HAY NUEVOS PEDIDOS", clase: "aviso-pedidos" }] : [];
  let agrupados = false;
  return dato.avisos.filter((a) => a.id > desde).sort((a, b) => a.id - b.id).flatMap((a) => {
    if (a.tipo === "nuevo" && dato.tipo !== "nuevo") {
      if (agrupados) return [];
      agrupados = true;
      return [{ id: `pedido-evento:${a.id}`, texto: "HAY NUEVOS PEDIDOS", clase: "aviso-pedidos" }];
    }
    return [{ id: `pedido-evento:${a.id}`, clase: "aviso-pedidos", texto: a.tipo === "cancelado"
      ? `Pedido ${a.pedido_id} cancelado` : a.tipo === "reprogramado" ? `Pedido ${a.pedido_id} reprogramado` : "HAY UN NUEVO PEDIDO" }];
  });
}
