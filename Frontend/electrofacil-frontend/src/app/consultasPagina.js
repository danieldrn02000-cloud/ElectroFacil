//reune las exportaciones de ese archivo bajo un alias
import { obtenerCarritoActual } from "../services/carrito.js";
import * as catalogo from "../services/catalogo.js";
import * as pedidos from "../services/pedidos.js";
import * as pagos from "../services/pagos.js";
import * as usuarios from "../services/usuarios.js";
import * as miscelaneos from "../services/miscelaneos.js";

//La funcion de este archivo es indicar que datos necesita cada página y que función permite obtenerlos
// Relaciona cada recurso con su función
export const CARGADORES = {
  productos: catalogo.obtenerProductos,
  carritoActual: obtenerCarritoActual,
  movimientos: catalogo.obtenerMovimientos,
  franjas: catalogo.obtenerFranjas,
  pedidos: pedidos.obtenerPedidos,
  detalles: pedidos.obtenerDetallesPedido,
  historialPedidos: pedidos.obtenerHistorialPedidos,
  reembolsos: pedidos.obtenerReembolsos,
  pagos: pagos.obtenerPagos,
  eventosPago: pagos.obtenerEventosPago,
  usuarios: usuarios.obtenerUsuarios,
  sesiones: usuarios.obtenerSesiones,
  notificaciones: miscelaneos.obtenerNotificaciones,
  informes: miscelaneos.obtenerInformes,
};

//se agrupan los recursos que utilizan varias paginas
const PEDIDOS = [
  "pedidos",
  "detalles",
  "productos",
  "franjas",
  "historialPedidos",
];
const REEMBOLSOS = [...PEDIDOS, "reembolsos", "pagos"];

// Indica que necesita cada pantalla
export const CONSULTAS_PAGINA = {
  Productos: ["productos"],
  Categoria: ["productos"],
  Producto: ["productos"],
  AnadirProducto: ["productos"],
  Inventario: ["productos"],
  NuevoAbastecimiento: ["productos"],
  Carrito: ["carritoActual"],
  Historial: ["movimientos"],
  detalle_movimiento: ["movimientos"],
  MisPedidos: PEDIDOS,
  Pedidos: PEDIDOS,
  DetallePedido: PEDIDOS,
  PedidoRealizado: PEDIDOS,
  Reprogramacion: PEDIDOS,
  CambioMetodoPago: PEDIDOS,
  FinalizarPedido: PEDIDOS,
  MisPagos: ["pagos"],
  EventosPago: ["eventosPago", "pagos"],
  MiSesion: ["sesiones"],
  Usuarios: ["usuarios", "sesiones"],
  DetalleUsuario: ["usuarios", "sesiones"],
  MotivoSuspensionBaja: ["usuarios"],
  Notificaciones: ["notificaciones"],
  DetalleNotificacion: ["notificaciones"],
  Informes: ["informes"],
  MisReembolsos: REEMBOLSOS,
  Reembolsos: REEMBOLSOS,
  DetalleReembolso: REEMBOLSOS,
};
