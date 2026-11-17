const DIAS = { Mon: 'Lun.', Tue: 'Mar.', Wed: 'Mie.', Thu: 'Jue.', Fri: 'Vie.', Sat: 'Sab.', Sun: 'Dom.' };

export function diaSemana(fecha, timeZone) {
  return DIAS[new Intl.DateTimeFormat('en-US', { weekday: 'short', ...(timeZone ? { timeZone } : {}) }).format(fecha)];
}

// Fechas ISO del backend, presentadas en la zona de la tienda.
export function formatearFecha(valor) {
  if (!valor) return "No disponible";

  const fecha = new Date(valor); //contruye un objeto DATE  

  //comprobar que la fecha se valida
  //getTime() devuelve el instante en milisegundos
  //isNan (not a numbet) permite detectar que la fecha sea válida.
  if (Number.isNaN(fecha.getTime())) return "No disponible";
  
  //Intl.DateTimeFormat es la herramienta nativa para presentar fechas segun su idioma y unas opciones:
  //"es-MX": formato en español de mexico
  return `${diaSemana(fecha, 'America/Mexico_City')} ${new Intl.DateTimeFormat("es-MX", {
    timeZone: 'America/Mexico_City',
    dateStyle: "medium", //fecha de extensión intermedia
    timeStyle: "short", //hora corta, normalemente sin segundso
  }).format(fecha)}`;
}

// PostgreSQL DATE no representa un instante UTC; conservar su día al mostrarlo en México.
export function formatearFechaCalendario(valor) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(valor ?? "")) return "No disponible";
  const [anio, mes, dia] = valor.split("-").map(Number);
  const fecha = new Date(anio, mes - 1, dia);
  
  return `${diaSemana(fecha)} ${new Intl.DateTimeFormat("es-MX", { dateStyle: "medium" }).format(fecha)}`;
}
