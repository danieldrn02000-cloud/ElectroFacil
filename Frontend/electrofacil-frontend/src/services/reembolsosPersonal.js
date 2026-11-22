import { peticion } from "./clienteHttp.js";

// El backend calcula importes y toma al revisor de la cookie autenticada.
export const decidirReembolso = ({ id, ...datos }) =>
  peticion(`/reembolsos-personal/${encodeURIComponent(id)}/decision`, {
    method: "POST",
    body: JSON.stringify(datos),
  });

// El importe no se envía: se registra una sola vez la devolución de la solicitud aprobada.
export const finalizarReembolso = ({ id, codigo }) =>
  peticion(`/reembolsos-personal/${encodeURIComponent(id)}/finalizar`, {
    method: 'POST', body: JSON.stringify({ codigo }),
  });

export const agregarCategoriaSinGarantia = (categoria_id) =>
  peticion("/reembolsos-personal/categorias-sin-garantia", {
    method: "POST",
    body: JSON.stringify({ categoria_id }),
  });

export const eliminarCategoriaSinGarantia = (id) =>
  peticion(
    `/reembolsos-personal/categorias-sin-garantia/${encodeURIComponent(id)}`,
    { method: "DELETE" },
  );

export const obtenerAvisosReembolsos = ({ signal } = {}) =>
  peticion("/reembolsos-personal/avisos/estado", { cache: "no-store", signal });

export const reconocerAvisosReembolsos = (hasta_evento) =>
  peticion("/reembolsos-personal/avisos/vistos", {
    method: "POST",
    body: JSON.stringify({ hasta_evento }),
  });
