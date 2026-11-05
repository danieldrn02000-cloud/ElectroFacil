import { peticion } from "./clienteHttp.js";

// Adaptador de inicio de sesión: envía solo los campos del DTO del backend.
export function iniciarSesion({ usuario_registro, password }) {
  return peticion(
    "/sesiones_usuarios/iniciar_sesion",
    {
      method: "POST",
      requiereSesion: false,
      body: JSON.stringify({ usuario_registro, password }),
    },
    "No se pudo iniciar sesión.",
  );
}

// Perfil de la sesión actual: el navegador envía automáticamente la cookie HttpOnly.
export function obtenerMiSesion({ signal, requiereSesion = false } = {}) {
  return peticion(
    "/sesiones_usuarios/mi_sesion",
    { signal, cache: "no-store", requiereSesion },
    "No se pudieron cargar los datos de tu sesión.",
  );
}

// Revocar la sesión antes de retirar el estado visual de autenticación.
export function cerrarMiSesion() {
  return peticion("/sesiones_usuarios/cerrar_sesion", { method: "POST" }, "No se pudo cerrar la sesión.");
}
