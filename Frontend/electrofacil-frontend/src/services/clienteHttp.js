import { obtenerMensajeError } from "../utils/obtenerMensajeError.js";
import { notificarSesionPerdida, obtenerVersionSesion } from "./eventosSesion.js";

// En desarrollo, el navegador usa su propio origen y Vite conecta con el backend.
// Así localhost, 127.0.0.1 y la IP LAN no mezclan hosts al enviar la cookie.
const API_URL = (import.meta.env.DEV ? "/api" : (import.meta.env.VITE_API_URL ?? "/api"))
  .replace(/\/$/, "");

// Las referencias de archivos usan el mismo backend y proxy que las peticiones.
export function urlArchivo(referencia) {
  return referencia?.startsWith("/media/") ? `${API_URL}${referencia}` : referencia;
}

export async function peticion(ruta, opciones = {}, mensajeError) {
  // Esta opción pertenece al cliente HTTP; no se envía como opción de fetch.
  const { requiereSesion = true, ...opcionesFetch } = opciones;
  const version = obtenerVersionSesion();
  let respuesta;
  try {
    respuesta = await fetch(`${API_URL}${ruta}`, {
      ...opcionesFetch,
      credentials: "include",
      headers: {
        // Para FormData, el navegador añade multipart/form-data con su boundary.
        ...(opciones.body && !(opciones.body instanceof FormData) ? { "Content-Type": "application/json" } : {}),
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
    // Un 401 de login representa credenciales incorrectas, no una sesión perdida.
    if (respuesta.status === 401 && requiereSesion && !opcionesFetch.signal?.aborted) {
      notificarSesionPerdida(version);
    }
    const error = new Error(
      obtenerMensajeError(contenido, respuesta.status, mensajeError),
    );
    // Permite distinguir credenciales rechazadas de errores de red o servidor.
    error.status = respuesta.status;
    error.diagnostico = contenido?.detail?.diagnostico;
    error.productos = contenido?.detail?.productos;
    error.tono = contenido?.detail?.tono;
    throw error;
  }
  return contenido;
}

// La URL conserva /api detrás del proxy y usa wss en despliegues HTTPS.
export function urlSocketPedidos(cliente = false) {
  const url = new URL(`${API_URL}/pedidos-flujo/${cliente ? "mis-avisos" : "avisos"}/ws`, window.location.href);
  url.protocol = url.protocol === "https:" ? "wss:" : "ws:";
  return url.href;
}

// Comparte el proxy y la autenticación HttpOnly, con cursor independiente al de pedidos.
export function urlSocketReembolsos() {
  const url = new URL(`${API_URL}/reembolsos-personal/avisos/ws`, window.location.href);
  url.protocol = url.protocol === 'https:' ? 'wss:' : 'ws:';
  return url.href;
}
