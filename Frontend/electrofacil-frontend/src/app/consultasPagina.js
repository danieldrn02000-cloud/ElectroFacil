import * as catalogo from "../services/catalogo.js";
import * as pedidos from "../services/pedidos.js";
import * as pagos from "../services/pagos.js";
import * as usuarios from "../services/usuarios.js";
import * as miscelaneos from "../services/miscelaneos.js";

// Servicios por recurso: el hook coordina consultas sin conocer URLs ni DTO de base de datos.
export const CARGADORES = {
  productos: catalogo.obtenerProductos,
  carritos: catalogo.obtenerCarritos,
  items: catalogo.obtenerItemsCarrito,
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
const PEDIDOS = [
  "pedidos",
  "detalles",
  "productos",
  "franjas",
  "historialPedidos",
];
const REEMBOLSOS = [...PEDIDOS, "reembolsos", "pagos"];

// Consultar solo los datos de la pantalla actual; los enlaces directos usan la misma carga.
export const CONSULTAS_PAGINA = {
  Productos: ["productos"],
  Categoria: ["productos"],
  Producto: ["productos"],
  AnadirProducto: ["productos"],
  Inventario: ["productos"],
  Carrito: ["carritos", "items"],
  Historial: ["movimientos"],
  MisPedidos: PEDIDOS,
  Pedidos: PEDIDOS,
  DetallePedido: PEDIDOS,
  PedidoRealizado: PEDIDOS,
  FinalizarPedido: PEDIDOS,
  MisPagos: ["pagos"],
  EventosPago: ["eventosPago", "pagos"],
  MiSesion: ["sesiones"],
  Usuarios: ["usuarios", "sesiones"],
  DetalleUsuario: ["usuarios", "sesiones"],
  Notificaciones: ["notificaciones"],
  Informes: ["informes"],
  MisReembolsos: REEMBOLSOS,
  Reembolsos: REEMBOLSOS,
  DetalleReembolso: REEMBOLSOS,
};
