// Etiquetas de decisión compartidas por el historial y la ficha del cliente.
export const etiquetaReembolso = (estado) =>
  ({
    pendiente: "Pendiente",
    aprobado: "Aprobado",
    denegado: "Denegado",
    cancelado: "Cancelado",
  })[estado] ?? estado;
