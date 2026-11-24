function instante(pedido) {
  for (const fecha of [pedido.fecha_programada, pedido.creado_en]) {
    const valor = Date.parse(fecha);
    if (Number.isFinite(valor)) return valor;
  }
  return null;
}

export function compararPedidos(a, b, priorizarPendientes = true) {
  const pendienteA = a.estado === 'pendiente';
  const pendienteB = b.estado === 'pendiente';
  if (priorizarPendientes && pendienteA !== pendienteB) return pendienteA ? -1 : 1;
  const fechaA = instante(a), fechaB = instante(b);
  if (fechaA === null || fechaB === null) {
    if (fechaA !== fechaB) return fechaA === null ? 1 : -1;
  }
  const direccion = priorizarPendientes && pendienteA ? 1 : -1;
  return direccion * ((fechaA - fechaB) || (Number(a.id) - Number(b.id)));
}
