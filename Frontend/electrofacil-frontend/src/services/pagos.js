import { listarLectura } from "./lecturas.js";

// Lecturas de pagos; los eventos completos se reservan al personal.
export const obtenerPagos = (opciones) => listarLectura("pagos", opciones);
export const obtenerPagosFisicos = (opciones) => listarLectura('pagos_fisicos', opciones);
export const obtenerEventosPago = (opciones) => listarLectura("eventos_pago", opciones);
