import { peticion } from "./clienteHttp.js";

// Adaptador de inicio de sesión: envía solo los campos del DTO del backend.
export function iniciarSesion({ usuario_registro, password, tipo_sesion }) {
  return peticion(
    "/sesiones_usuarios/iniciar_sesion",
    {
      method: "POST",
      body: JSON.stringify({ usuario_registro, password, tipo_sesion }),
    },
    "No se pudo iniciar sesión.",
  );
}
