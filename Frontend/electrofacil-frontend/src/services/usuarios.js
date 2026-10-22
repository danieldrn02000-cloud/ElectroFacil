import { peticion } from "./clienteHttp.js";

// Adaptador de registro: reutiliza conexión, cookies y errores HTTP comunes.
export function registrarCliente(datos) {
  return peticion(
    "/usuarios/",
    {
      method: "POST",
      body: JSON.stringify(datos),
    },
    "No se pudo crear la cuenta.",
  );
}
