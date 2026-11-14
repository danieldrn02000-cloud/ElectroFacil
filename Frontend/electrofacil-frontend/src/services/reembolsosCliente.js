import { peticion } from "./clienteHttp.js";

// La cookie identifica al cliente; el navegador solo envía la línea, motivo y clave de reintento.
export const solicitarReembolso = (datos) =>
  peticion("/mis-reembolsos", { method: "POST", body: JSON.stringify(datos) });

export const cancelarReembolso = (id) =>
  peticion(`/mis-reembolsos/${encodeURIComponent(id)}/cancelar`, {
    method: "POST",
  });
