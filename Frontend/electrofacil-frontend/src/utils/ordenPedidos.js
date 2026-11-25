//obtiene el primer valor de fecha válido: fecha programada en y creado en
function instante(pedido) {
  //convierte cada fecha a milisegundos mediante date.parse. 
  for (const fecha of [pedido.fecha_programada, pedido.creado_en]) {
    const valor = Date.parse(fecha);
    if (Number.isFinite(valor)) return valor;
  }
  return null; //si ninguna es válida, devuelve null
}

export function compararPedidos(a, b, priorizarPendientes = true) {
  //detecta si cada pedido está pendiente, si uno esta pendiente y el otro no, el pendiente aparece primero 
  const pendienteA = a.estado === 'pendiente';
  const pendienteB = b.estado === 'pendiente';
  if (priorizarPendientes && pendienteA !== pendienteB) return pendienteA ? -1 : 1;
  
  //si ambos tienen el mismo tipo de estado, continua con las fechas
  const fechaA = instante(a), fechaB = instante(b);
  if (fechaA === null || fechaB === null) {
    if (fechaA !== fechaB) return fechaA === null ? 1 : -1;
  }

  //la dirección depende si: están pendientes orden ascendente y no pendiente orden descendente
  const direccion = priorizarPendientes && pendienteA ? 1 : -1;
  return direccion * ((fechaA - fechaB) || (Number(a.id) - Number(b.id))); 
}
