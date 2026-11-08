// Todas las franjas se filtran en la misma zona usada por el backend.
export function partesFechaPedido(valor) {
  if (!valor) return { fecha: "", hora: "" };
  const partes = new Intl.DateTimeFormat("en-GB", {
    timeZone: "America/Mexico_City",
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    hourCycle: "h23",
  }).formatToParts(new Date(valor));
  const p = Object.fromEntries(partes.map((p) => [p.type, p.value]));
  return {
    fecha: `${p.year}-${p.month}-${p.day}`,
    hora: `${p.hour}:${p.minute}`,
  };
}

export function formatearFechaPedido(valor) {
  return valor
    ? new Intl.DateTimeFormat("es-MX", {
        timeZone: "America/Mexico_City",
        dateStyle: "medium",
        timeStyle: "short",
      }).format(new Date(valor))
    : "No disponible";
}
