//obtiene el primer valor de fecha válido: fecha programada en y creado en
function instante(pedido) {
  //convierte cada fecha a milisegundos mediante date.parse. 
  for (const fecha of [pedido.fecha_programada, pedido.creado_en]) {
    const valor = Date.parse(fecha);
    if (Number.isFinite(valor)) return valor;
  }
  return null; //si ninguna es válida, devuelve null
}

// La prórroga sigue a los listos; las ventas en mostrador ya están finalizadas.
const JERARQUIA = { pendiente: 0, listo: 1, prorroga: 2, cancelado: 3, finalizado: 4, mostrador: 4 };

export function compararPedidos(a, b, priorizarPendientesYListos = true, agruparEstados = true) {
  const jerarquiaA = JERARQUIA[a.estado] ?? 5;
  const jerarquiaB = JERARQUIA[b.estado] ?? 5;
  if (priorizarPendientesYListos) {
    // Con un filtro, los estados posteriores a listo se comparan directamente por fecha.
    const prioridadA = agruparEstados ? jerarquiaA : Math.min(jerarquiaA, JERARQUIA.prorroga);
    const prioridadB = agruparEstados ? jerarquiaB : Math.min(jerarquiaB, JERARQUIA.prorroga);
    const diferencia = prioridadA - prioridadB;
    if (diferencia) return diferencia;
  }

  //si ambos tienen el mismo tipo de estado, continua con las fechas
  const fechaA = instante(a), fechaB = instante(b);
  if (fechaA === null || fechaB === null) {
    if (fechaA !== fechaB) return fechaA === null ? 1 : -1;
  }

  const direccion = priorizarPendientesYListos && jerarquiaA <= JERARQUIA.listo ? 1 : -1;
  return direccion * ((fechaA - fechaB) || (Number(a.id) - Number(b.id))); 
}
