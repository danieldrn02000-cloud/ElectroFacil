import { peticion } from "./clienteHttp.js";

// Solo transporte: el backend comprueba el rol, el usuario objetivo, el motivo y el periodo.
const ruta = (registro) => `/administracion/usuarios/${encodeURIComponent(registro)}`;

export const restringirUsuario = (registro, datos) => peticion(`${ruta(registro)}/restriccion`, {
  method: "POST", body: JSON.stringify(datos),
}, "No se pudo aplicar la suspensión o baja.");

export const reactivarUsuario = (registro) => peticion(`${ruta(registro)}/reactivar`, { method: "POST" }, "No se pudo anular la restricción.");
export const cerrarSesionesUsuario = (registro) => peticion(`${ruta(registro)}/cerrar-sesiones`, { method: "POST" }, "No se pudieron cerrar las sesiones del usuario.");
export const cambiarRolUsuario = (registro, rol) => peticion(`${ruta(registro)}/rol`, { method: "PATCH", body: JSON.stringify({ rol }) }, "No se pudo cambiar el rol.");
