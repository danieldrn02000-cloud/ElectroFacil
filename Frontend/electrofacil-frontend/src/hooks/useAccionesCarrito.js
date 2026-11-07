import { crearPedidoFisico } from "../services/pedidos.js";
import * as carrito from "../services/carrito.js";

const ACCIONES = new Set(["anadir-carrito", "anadir-pedido-fisico", "añadir-pedido-fisico", "cambiar-cantidad", "quitar-carrito", "confirmar-pedido"]);
export const esAccionCarrito = (nombre) => ACCIONES.has(nombre);

// Coordinación de escrituras: actualizar la lectura sin perder el formulario del carrito.
export function useAccionesCarrito({ rol, actualizarCarrito, actualizarCatalogo, aviso, navegar }) {
  return async function gestionar(nombre, datos) {

    if (nombre === "confirmar-pedido") {

      
      try {
        const pedido = await (rol === "cliente" ? crearPedidoFisico(datos) : carrito.venderMostrador(datos));
        actualizarCatalogo();
        if (rol === "cliente") navegar("PedidoRealizado", pedido, true);
        aviso(rol === "cliente" ? `Pedido #${pedido.id} creado. Pagarás al recogerlo en tienda.` : `Pedido #${pedido.id} entregado. Total: $${Number(pedido.total).toFixed(2)}.`);
        return pedido;
      } catch (error) {
        // Un precio o una cantidad modificados exigen revisar un resumen nuevo.
        if (error.status === 409) { actualizarCatalogo(); aviso(error.message, error.tono ?? "advertencia"); }
        throw error;
      }
    }
    let resultado;
    
    if (nombre === "cambiar-cantidad") resultado = await carrito.cambiarCantidad(datos.id, datos.delta);
    else if (nombre === "quitar-carrito") resultado = await carrito.quitarArticulo(datos.id);
    else {
      try { resultado = await carrito.agregarProducto(datos.id); }
      catch (error) { aviso(error.message, error.tono ?? "advertencia"); throw error; }
      aviso("Producto añadido al carrito.");
    }
    actualizarCarrito(resultado);
    return resultado;
  };
}
