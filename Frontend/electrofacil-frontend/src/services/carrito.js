import { peticion } from "./clienteHttp.js";

// El servidor calcula precios, existencias, propietario y total desde la sesión.
export const obtenerCarritoActual = ({ signal } = {}) =>
  peticion("/mi-carrito", { signal, cache: "no-store" });

export const obtenerHorarios = ({ signal } = {}) =>
  peticion("/mi-carrito/horarios", { signal, cache: "no-store" });

export const agregarProducto = (producto_id) =>
  peticion("/mi-carrito/items", {
    method: "POST",
    body: JSON.stringify({ producto_id, cantidad: 1 }),
  });
export const cambiarCantidad = (id, delta) =>
  peticion(`/mi-carrito/items/${id}`, {
    method: "PATCH",
    body: JSON.stringify({ delta }),
  });
export const quitarArticulo = (id) =>
  peticion(`/mi-carrito/items/${id}`, { method: "DELETE" });
export const venderMostrador = ({ carrito_id, revision, metodo }) =>
  peticion("/mi-carrito/mostrador", {
    method: "POST",
    body: JSON.stringify({ carrito_id, revision, metodo }),
  });
