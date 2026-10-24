// Fechas ISO del backend, presentadas según la zona horaria del navegador.
export function formatearFecha(valor) {
  if (!valor) return "No disponible";
  const fecha = new Date(valor);
  if (Number.isNaN(fecha.getTime())) return "No disponible";
  return new Intl.DateTimeFormat("es-MX", {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(fecha);
}
