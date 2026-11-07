import { peticion } from "./clienteHttp.js";
import { obtenerRegistroPendiente, reenviarCodigo } from "./usuarios.js";

// Las cookies HttpOnly vinculan cada solicitud: la URL solo elige una interfaz.
const opciones = (method, datos, requiereSesion = false) => ({
  method,
  requiereSesion,
  ...(datos ? { body: JSON.stringify(datos) } : {}),
  cache: "no-store",
});
export const solicitarAltaUsuario = (datos) =>
  peticion(
    "/cuenta/alta/solicitar",
    opciones("POST", datos, true),
    "No se pudo solicitar el alta.",
  );
  
export const confirmarAltaUsuario = (codigo) =>
  peticion(
    "/cuenta/alta/confirmar",
    opciones("POST", { codigo }, true),
    "No se pudo confirmar el alta.",
  );

export const solicitarRecuperacion = (registro) =>
  peticion(
    "/cuenta/recuperacion/solicitar",
    opciones("POST", { registro }),
    "No se pudo solicitar la recuperación.",
  );

export const verificarRecuperacion = (codigo) =>
  peticion(
    "/cuenta/recuperacion/verificar",
    opciones("POST", { codigo }),
    "No se pudo verificar el código.",
  );

export const obtenerAutorizacion = (signal) =>
  peticion(
    "/cuenta/recuperacion/autorizacion",
    { ...opciones("GET"), signal },
    "Primero debes verificar el código.",
  );

export const restablecerPassword = ({ nueva, confirmar }) =>
  peticion(
    "/cuenta/recuperacion/restablecer",
    opciones("POST", { nueva, confirmar }),
    "No se pudo restablecer la contraseña.",
  );

export const cambiarPassword = (datos) =>
  peticion(
    "/cuenta/password",
    opciones("PATCH", datos, true),
    "No se pudo actualizar la contraseña.",
  );

export const cancelarRecuperacion = () =>
  peticion(
    "/cuenta/recuperacion",
    opciones("DELETE"),
    "No se pudo cancelar la recuperación.",
  );

// Lista cerrada de propósitos; nunca se construyen endpoints desde texto arbitrario.
const prefijos = { alta: "/cuenta/alta", recuperacion: "/cuenta/recuperacion" };
export function obtenerCodigoPendiente(flujo, signal) {
  if (!prefijos[flujo]) return obtenerRegistroPendiente(signal);
  return peticion(`${prefijos[flujo]}/pendiente`, {
    ...opciones("GET", null, flujo === "alta"),
    signal,
  });
}
export function reenviarCodigoCuenta(flujo) {
  if (!prefijos[flujo]) return reenviarCodigo();
  return peticion(
    `${prefijos[flujo]}/reenviar`,
    opciones("POST", null, flujo === "alta"),
  );
}
