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
    if (!error.status || error.status >= 500) {
      error.message =
        operacion === "iniciar"
          ? "No pudimos abrir Mercado Pago. Inténtalo nuevamente."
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

export const consultarCheckout = (id, signal) =>
  checkout("consultar", `/checkout/${encodeURIComponent(id)}`, { signal });

export const reintentarCheckout = (id) =>
  checkout("reintentar", `/checkout/${encodeURIComponent(id)}/reintentar`, {
    method: "POST",
  });
