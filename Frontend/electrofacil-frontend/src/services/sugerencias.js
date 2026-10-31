import { peticion } from "./clienteHttp.js";

// Solo opinión en el alta: no enviar registro, correo, fecha ni datos de sesión.
export function enviarSugerencia(opinion) {
  return peticion("/sugerencias/", {
    method: "POST", body: JSON.stringify({ opinion }),
  }, "No se pudo enviar tu sugerencia. Inténtalo nuevamente.");
}

// El día del calendario corresponde a la misma zona del navegador que presenta las fechas.
export async function obtenerSugerencias({ fecha, desplazamiento = 0, signal } = {}) {
  const parametros = new URLSearchParams({ limite: "21", desplazamiento: String(desplazamiento) });
  if (fecha) {
    parametros.set("fecha", fecha);
    parametros.set("zona_horaria", Intl.DateTimeFormat().resolvedOptions().timeZone);
  }
  const filas = await peticion(`/sugerencias/?${parametros}`, { signal, cache: "no-store" },
    "No se pudieron cargar las sugerencias.");
  if (!Array.isArray(filas)) throw new Error("El servidor no devolvió una lista de sugerencias válida.");
  // La fila adicional permite saber si existe otra página, sin descargar todo el historial.
  return { filas: filas.slice(0, 20), hayMas: filas.length > 20 };
}
