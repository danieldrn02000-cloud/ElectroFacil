import { registrarSalidaPasarela, resolverRetornoPasarela } from '../services/retornoPasarela.js';
import { iniciarCheckout } from '../services/checkout.js';
import { crearPedidoFisico } from "../services/pedidos.js";
import * as carrito from "../services/carrito.js";

const ACCIONES = new Set(["retomar-checkout","anadir-carrito", "anadir-pedido-fisico", "añadir-pedido-fisico", "cambiar-cantidad", "quitar-carrito", "confirmar-pedido"]);
export const esAccionCarrito = (nombre) => ACCIONES.has(nombre);

// Coordinación de escrituras: actualizar la lectura sin perder el formulario del carrito.
export function useAccionesCarrito({ rol, actualizarCarrito, actualizarCatalogo, aviso, navegar }) {
  return async function gestionar(nombre, datos) {

    if(nombre==='retomar-checkout') {
      const resultado=await resolverRetornoPasarela(datos.id);
      if(resultado.carrito)actualizarCarrito(resultado.carrito);
      if(resultado.pedido_id)navegar(resultado.pedido_objetivo_id ? 'DetallePedido' : 'PedidoRealizado',{id:resultado.pedido_id},true);
      else if(resultado.estado==='cancelado' && resultado.pedido_objetivo_id)navegar('DetallePedido',{id:resultado.pedido_objetivo_id},true);
      else if(datos.desde==='Carrito' && resultado.estado!=='cancelado')navegar('ProcesandoPago',{id:resultado.id},true);
      return resultado;
    }
    if (nombre === "confirmar-pedido") {
      try {
        //si el usuario es cliente y su metodo es virutal
        if (rol === "cliente" && datos.metodo === "virtual") {
          // El método es local; el backend recibe solo los datos del carrito.
          const {metodo: _metodo, usar_wallet: usarWallet, ...solicitud} = datos;
          const intento = await iniciarCheckout(solicitud);
          // Conservar el carrito antes de salir permite resolver el regreso sin pagos.
          if (intento.pedido_id) navegar('PedidoRealizado',{id:intento.pedido_id},true);
          else if (['cancelando','revision'].includes(intento.estado))navegar('ProcesandoPago',{id:intento.id},true);
          else {
            registrarSalidaPasarela(intento.id);
            if (!usarWallet) {
              navegar('Carrito',null,true);
              window.location.assign(intento.checkout_url);
            }
          }
          return intento;
        }

        const {metodo: _metodo, ...fisico} = datos;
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
