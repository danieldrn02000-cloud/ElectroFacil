// Fechas ISO del backend, presentadas según la zona horaria del navegador.
export function formatearFecha(valor) {
  if (!valor) return "No disponible";

  const fecha = new Date(valor); //contruye un objeto DATE  

  //comprobar que la fecha se valida
  //getTime() devuelve el instante en milisegundos
  //isNan (not a numbet) permite detectar que la fecha sea válida.
  if (Number.isNaN(fecha.getTime())) return "No disponible";
  
  //Intl.DateTimeFormat es la herramienta nativa para presentar fechas segun su idioma y unas opciones:
  //"es-MX": formato en español de mexico
  return new Intl.DateTimeFormat("es-MX", {
    dateStyle: "medium", //fecha de extensión intermedia
    timeStyle: "short", //hora corta, normalemente sin segundso
  }).format(fecha); //devuelve el texto formateado como fecha.
}
