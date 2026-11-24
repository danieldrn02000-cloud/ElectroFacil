const zona = "America/Mexico_City";
const formatoMoneda = new Intl.NumberFormat("es-MX", {
  style: "currency",
  currency: "MXN",
});
export const monedaInforme = (valor) =>
  formatoMoneda.format(Number(valor || 0));

export function hoyMexico(ahora = new Date()) {
  const partes = new Intl.DateTimeFormat("en", {
    timeZone: zona,
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  }).formatToParts(ahora);
  
  const datos = Object.fromEntries(
    partes.map(({ type, value }) => [type, value]),
  );
  return `${datos.year}-${datos.month}-${datos.day}`;
}

export function sumarDias(fecha, cantidad) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(fecha || "")) return "";
  
  const dia = new Date(`${fecha}T12:00:00Z`);
  if (Number.isNaN(dia.getTime()) || dia.toISOString().slice(0, 10) !== fecha)
    return "";
  dia.setUTCDate(dia.getUTCDate() + cantidad);
  return dia.toISOString().slice(0, 10);
}

export function lunesSemana(fecha) {
  if (!sumarDias(fecha, 0)) return "";
  
  const dia = new Date(`${fecha}T12:00:00Z`).getUTCDay();
  return sumarDias(fecha, -((dia + 6) % 7));
}

export function textoVariacion(valor, nombre = "ventas") {
  if (valor === null)
    return `La semana anterior no registró ${nombre}; no hay una base para calcular el porcentaje.`;
  if (valor === 0)
    return `Sin cambio en ${nombre} respecto a la semana anterior.`;
  const porcentaje = new Intl.NumberFormat("es-MX", {
    maximumFractionDigits: 1,
  }).format(Math.abs(valor));
  return `Se registró ${valor > 0 ? "un aumento" : "una disminución"} del ${porcentaje}% en ${nombre} respecto a la semana anterior.`;
}

export function escalaHorizontal(valores) {
  const maximo = valores.reduce(
    (max, v) => (Number.isFinite(v) && v > max ? v : max),
    1,
  );
  const base = 10 ** Math.floor(Math.log10(maximo / 4));
  const paso = Math.max(
    1,
    [1, 2, 5, 10].map((n) => n * base).find((n) => n >= maximo / 4),
  );
  const limite = Math.ceil(maximo / paso) * paso;
  return {
    limite,
    marcas: Array.from({ length: limite / paso + 1 }, (_, i) => i * paso),
  };
}
