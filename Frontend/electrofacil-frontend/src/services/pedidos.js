import { listarLectura } from "./lecturas.js";

// Lecturas de pedidos y sus relaciones; la propiedad se verifica en el backend.
export const obtenerPedidos = (opciones) => listarLectura("pedidos", opciones);
export const obtenerDetallesPedido = (opciones) =>
  listarLectura("detalles", opciones);
export const obtenerHistorialPedidos = (opciones) =>
  listarLectura("historial_pedidos", opciones);
export const obtenerReembolsos = (opciones) =>
  listarLectura("reembolsos", opciones);

// Transiciones completas autorizadas por el servidor.
import { peticion } from "./clienteHttp.js";
export const crearPedidoFisico = (datos) =>
  peticion("/pedidos-flujo/cliente", {
    method: "POST",
    body: JSON.stringify(datos),
  });

export const marcarDetalleListo = (pedido, detalle) =>
  peticion(`/pedidos-flujo/${pedido}/detalles/${detalle}/listo`, {
    method: "POST",
  });

export const marcarPedidoListo = (pedido) =>
  peticion(`/pedidos-flujo/${pedido}/listo`, { method: "POST" });

export const entregarPedido = (
  pedido,
  { metodo, identificacion, credencial },
) =>
  peticion(`/pedidos-flujo/${pedido}/entregar`, {
    method: "POST",
    body: JSON.stringify({ metodo, identificacion, credencial }),
  });

export const obtenerRecoleccion = (pedido, signal) =>
  peticion(`/pedidos-flujo/${pedido}/recoleccion`, {
    signal,
    cache: "no-store",
  });

export const cancelarPedido = (pedido) => peticion(`/pedidos-flujo/${pedido}/cancelar`, { method: "POST" });
export const reprogramarPedido = (pedido, fecha_programada) => peticion(`/pedidos-flujo/${pedido}/reprogramar`, {
  method: "POST", body: JSON.stringify({ fecha_programada }),
});

export const obtenerAvisosPedidos = (cliente = false, { signal } = {}) =>
  peticion(`/pedidos-flujo/${cliente ? "mis-avisos" : "avisos"}/estado`, {
    cache: "no-store",
    signal,
  });

export const reconocerAvisosPedidos = (hasta_evento, cliente = false) =>
  peticion(`/pedidos-flujo/${cliente ? "mis-avisos" : "avisos"}/vistos`, {
    method: "POST",
    body: JSON.stringify({ hasta_evento }),
  });

export const obtenerCodigoDevolucion = (pedido, signal) =>
  peticion(`/pedidos-flujo/${pedido}/devolucion`, { signal, cache: "no-store" });

export const solicitarDevolucion = (pedido) =>
  peticion(`/pedidos-flujo/${pedido}/devolucion`, { method: "POST" });

export const finalizarDevolucion = (pedido, codigo) =>
  peticion(`/pedidos-flujo/${pedido}/devolucion/finalizar`, {
    method: "POST",
    body: JSON.stringify({ codigo }),
  });
