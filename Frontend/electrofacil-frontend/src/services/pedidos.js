import { listarLectura } from "./lecturas.js";

// Lecturas de pedidos y sus relaciones; la propiedad se verifica en el backend.
export const obtenerPedidos = (opciones) => listarLectura("pedidos", opciones);
export const obtenerDetallesPedido = (opciones) => listarLectura("detalles", opciones);
export const obtenerHistorialPedidos = (opciones) => listarLectura("historial_pedidos", opciones);
export const obtenerReembolsos = (opciones) => listarLectura("reembolsos", opciones);
