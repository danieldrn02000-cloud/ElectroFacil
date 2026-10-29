import { listarLectura } from "./lecturas.js";

// Lecturas del catálogo y del único carrito activo de la identidad autenticada.
export const obtenerProductos = (opciones) => listarLectura("productos", opciones);
export const obtenerCarritos = (opciones) => listarLectura("carritos", opciones);
export const obtenerItemsCarrito = (opciones) => listarLectura("items", opciones);
export const obtenerMovimientos = (opciones) => listarLectura("movimientos", opciones);
export const obtenerFranjas = (opciones) => listarLectura("franjas", opciones);
