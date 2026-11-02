import { listarLectura } from "./lecturas.js";
import { peticion } from "./clienteHttp.js";

// Adaptador de registro: reutiliza conexión, cookies y errores HTTP comunes.
export function registrarCliente(datos) {
  return peticion(
    "/registro/solicitar",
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

// El token del registro pendiente y el de sesión viajan solo en cookies HttpOnly.
export const obtenerRegistroPendiente = (signal) => peticion('/registro/pendiente', { requiereSesion:false, signal, cache:'no-store' }, 'No se pudo recuperar el registro pendiente.');
export const reenviarCodigo = () => peticion('/registro/reenviar', { requiereSesion:false, method:'POST' }, 'No se pudo reenviar el código.');
export const confirmarRegistro = (codigo) => peticion('/registro/confirmar', { requiereSesion:false, method:'POST', body:JSON.stringify({codigo}) }, 'No se pudo verificar el código.');
