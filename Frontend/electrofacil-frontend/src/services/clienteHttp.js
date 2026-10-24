import { obtenerMensajeError } from "../utils/obtenerMensajeError.js";

// Transporte HTTP compartido: Vite redirige /api al backend en desarrollo.
<<<<<<< HEAD
const API_URL = (import.meta.env.VITE_API_URL ?? "http:127.0.0.1:8000").replace(/\/$/, "");
=======
const API_URL = (import.meta.env.VITE_API_URL ?? "/api").replace(/\/$/, "");
>>>>>>> 32d696a637703cf3449dac5bd3ac6d01f34369f5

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
  } catch (error) {
    if (error.name === "AbortError") throw error;
    throw new Error(
      "No se pudo conectar con el servidor. Inténtalo nuevamente.",
    );
  }

  // El token permanece en la cookie HttpOnly; no se lee ni guarda en JavaScript.
  if (respuesta.status === 204) return null;
  const contenido = await respuesta.json().catch(() => null);//convertir de json a js
  if (!respuesta.ok) {
    const error = new Error(
      obtenerMensajeError(contenido, respuesta.status, mensajeError),
    );
    // Permite distinguir credenciales rechazadas de errores de red o servidor.
    error.status = respuesta.status;
    throw error;
  }
  return contenido;
}
