import { listarLectura } from "./lecturas.js";
import { peticion } from "./clienteHttp.js";

// Adaptador de registro: reutiliza conexión, cookies y errores HTTP comunes.
export function registrarCliente(datos) {
  return peticion(
    "/usuarios/",
    {
      method: "POST",
      requiereSesion: false,
      body: JSON.stringify(datos),
    },
    "No se pudo crear la cuenta.",
  );
}

// Lecturas públicas para administración y sesiones, sin hashes ni contraseñas.
export const obtenerUsuarios = (opciones) => listarLectura("usuarios", opciones);
export const obtenerSesiones = (opciones) => listarLectura("sesiones", opciones);
