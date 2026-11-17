import { esFalloTemporalCheckout } from "../utils/reintentoCheckout.js";
import { peticion } from "./clienteHttp.js";
import { diagnosticoCheckout } from "../utils/diagnosticoCheckout.js";

// El diagnóstico vive en DevTools; la interfaz recibe instrucciones sin detalles de infraestructura.
async function checkout(operacion, ruta, opciones = {}) {
  try {
    return await peticion(ruta, opciones);
  } catch (error) {
    if (error.name === "AbortError") throw error;
    console.error(
      "[ElectroFacil][Checkout]",
      diagnosticoCheckout(operacion, error),
    );
    error.reintentable = esFalloTemporalCheckout(error);
    if (!error.reintentable && error.diagnostico) {
      error.message =
        operacion === "cancelar"
          ? "No pudimos confirmar la cancelación. Tus reservas se conservan y el pago necesita revisión."
          : "El pago necesita revisión antes de confirmar tu pedido. No vuelvas a pagar.";
    } else if (!error.status || error.status >= 500) {
      error.message =
        operacion === "iniciar"
          ? "No pudimos abrir Mercado Pago. Inténtalo nuevamente."
          : operacion === "cancelar"
            ? "No pudimos confirmar la cancelación todavía. Tus reservas se conservan."
            : operacion === "reintentar"
              ? "No pudimos reabrir el pago. Vuelve a intentarlo en un momento."
              : "No pudimos comprobar tu pago todavía. Volveremos a consultar su resultado.";
    }
    throw error;
  }
}
export const iniciarCheckout = (datos) =>
  checkout("iniciar", "/checkout/iniciar", {
    method: "POST",
    body: JSON.stringify(datos),
  });

export const consultarCheckout = (id, signal, revisar = false) =>
  checkout(
    "consultar",
    `/checkout/${encodeURIComponent(id)}${revisar ? "?revisar=true" : ""}`,
    { signal },
  );

export const reintentarCheckout = (id) =>
  checkout("reintentar", `/checkout/${encodeURIComponent(id)}/reintentar`, {
    method: "POST",
  });

export const cancelarCheckout = (id) =>
  checkout("cancelar", `/checkout/${encodeURIComponent(id)}/cancelar`, {
    method: "POST",
  });

export const abandonarCheckout = (id) =>
  checkout("abandonar", `/checkout/${encodeURIComponent(id)}/abandonar`, {
    method: "POST",
  });

//CAMBIO DE METODO DE PAGO
export const iniciarPagoPedido = (id) =>
  checkout("iniciar", `/checkout/pedido/${encodeURIComponent(id)}/iniciar`, {
    method: "POST",
  });

export const cambiarPagoMostrador = (id) =>
  checkout("cambiar", `/checkout/${encodeURIComponent(id)}/mostrador`, {
    method: "POST",
  });
  
export const consultarPagoPedido = (id, signal) =>
  checkout("consultar", `/checkout/pedido/${encodeURIComponent(id)}/actual`, {
    signal,
  });
