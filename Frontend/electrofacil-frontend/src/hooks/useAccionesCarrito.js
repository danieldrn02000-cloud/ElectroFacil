import { iniciarCheckout } from '../services/checkout.js';
import { crearPedidoFisico } from "../services/pedidos.js";
import * as carrito from "../services/carrito.js";

const ACCIONES = new Set(["anadir-carrito", "anadir-pedido-fisico", "añadir-pedido-fisico", "cambiar-cantidad", "quitar-carrito", "confirmar-pedido"]);
export const esAccionCarrito = (nombre) => ACCIONES.has(nombre);

// Coordinación de escrituras: actualizar la lectura sin perder el formulario del carrito.
export function useAccionesCarrito({ rol, actualizarCarrito, actualizarCatalogo, aviso, navegar }) {
  return async function gestionar(nombre, datos) {

    if (nombre === "confirmar-pedido") {
      try {
        //si el usuario es cliente y su metodo es virutal
        if (rol === "cliente" && datos.metodo === "virtual") {
          //se obtienen metodo, pestaña y solicitud
          const {metodo: _metodo, pestaña, ...solicitud} = datos;
          
          try {
            if (!pestaña) throw new Error("Permite ventanas emergentes para abrir Mercado Pago.");
            //se inicia un intento de inciar checkout
            const intento = await iniciarCheckout(solicitud);
            //nos vamos a pestaña aparte y navegamos a procesando pago
            pestaña.location.href = intento.checkout_url;
            navegar("ProcesandoPago", {id:intento.id});
            return intento;
            //atrapamos erroers
          } catch (error) { pestaña?.close(); throw error; }
        }

        const {metodo: _metodo, pestaña: _pestaña, ...fisico} = datos;
        //segun el rol es el tipo de pedido
        const pedido = await (rol === "cliente" ? crearPedidoFisico(fisico) : carrito.venderMostrador(datos));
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
