import { obtenerMensajeError } from "../utils/obtenerMensajeError.js";

// Transporte HTTP compartido: Vite redirige /api al backend en desarrollo.
const API_URL = (import.meta.env.VITE_API_URL ?? "localhost:8000").replace(/\/$/, "");

export async function peticion(ruta, opciones = {}, mensajeError) {
  let respuesta;
  try {
    respuesta = await fetch(`${API_URL}${ruta}`, {
      ...opciones,
      credentials: "include",
      headers: {
        ...(opciones.body ? { "Content-Type": "application/json" } : {}),
        ...opciones.headers,
      },
    });
  } catch {
    throw new Error(
      "No se pudo conectar con el servidor. Inténtalo nuevamente.",
    );
  }

  // El token permanece en la cookie HttpOnly; no se lee ni guarda en JavaScript.
  if (respuesta.status === 204) return null;
  const contenido = await respuesta.json().catch(() => null);//convertir de json a js
  if (!respuesta.ok) {
    throw new Error(
      obtenerMensajeError(contenido, respuesta.status, mensajeError),
    );
  }
  return contenido;
}
