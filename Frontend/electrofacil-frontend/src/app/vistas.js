import SolicitarReembolso from '../pages/cliente/solicitarReembolso.jsx';
import SolicitudRealizada from '../pages/cliente/solicitudRealizada.jsx';
import CategoriasSinGarantia from '../pages/cliente/CategoriasSinGarantia.jsx';
import ProcesandoPago, { FalloPago } from '../pages/cliente/ProcesandoPago.jsx';
import DetalleMovimiento from '../pages/trabajador/detalle_movimiento.jsx';
import NuevoAbastecimiento from "../pages/trabajador/NuevoAbastecimiento.jsx";
// importaciones de las paginas

import iAcceso from "../pages/inicio/Acceso.jsx";
import iBienvenida from "../pages/inicio/Bienvenida.jsx";
import iIniciarSesion from "../pages/inicio/IniciarSesion.jsx";
import iRegistro from "../pages/inicio/Registro.jsx";

import cCategoria from "../pages/cliente/Categoria.jsx";
import cDetallePedido from "../pages/cliente/DetallePedido.jsx";
import cDetalleReembolso from "../pages/cliente/DetalleReembolso.jsx";
import cMiSesion from "../pages/cliente/MiSesion.jsx";
import cMisPedidos from "../pages/cliente/MisPedidos.jsx";
import cMisReembolsos from "../pages/cliente/MisReembolsos.jsx";
import cPrincipal from "../pages/cliente/Principal.jsx";
import cProducto from "../pages/cliente/Producto.jsx";
import cProductos from "../pages/cliente/Productos.jsx";
import cCarrito from "../pages/cliente/carrito.jsx";
import cPedidoRealizado from "../pages/cliente/pedidoRealizado.jsx";
import Reprogramacion from "../pages/cliente/Reprogramacion.jsx";
import CambioMetodoPago from "../pages/cliente/CambioMetodoPago.jsx";

import tAnadirCategoria from "../pages/trabajador/AnadirCategoria.jsx";
import tAnadirProducto from "../pages/trabajador/AnadirProducto.jsx";
import tCategoria from "../pages/trabajador/Categoria.jsx";
import tDetallePedido from "../pages/trabajador/DetallePedido.jsx";
import tDetalleReembolso from "../pages/trabajador/DetalleReembolso.jsx";
import tFinalizarPedido from "../pages/trabajador/FinalizarPedido.jsx";
import tHistorial from "../pages/trabajador/Historial.jsx";
import tInformes from "../pages/trabajador/Informes.jsx";
import tInventario from "../pages/trabajador/Inventario.jsx";
import tPanel from "../pages/trabajador/Panel.jsx";
import tPedidos from "../pages/trabajador/Pedidos.jsx";
import tProducto from "../pages/trabajador/Producto.jsx";
import tReembolsos from "../pages/trabajador/Reembolsos.jsx";
import tCategoriasSinGarantia from '../pages/trabajador/CategoriasSinGarantia.jsx';
import tCarrito from "../pages/trabajador/carrito.jsx";

import aPanel from "../pages/administrador/Panel.jsx";
import cAnadirSugerencia from "../pages/cliente/AnadirSugerencia.jsx";
import cAgradecimientoSugerencia from "../pages/cliente/AgradecimientoSugerencia.jsx";
import aSugerencias from "../pages/administrador/Sugerencias.jsx";
import aUsuarios from "../pages/administrador/Usuarios.jsx";

import cMisPagos from "../pages/cliente/MisPagos.jsx";
import tEventosPago from "../pages/trabajador/EventosPago.jsx";
import tNotificaciones from "../pages/trabajador/Notificaciones.jsx";
import aAnadirUsuario from "../pages/administrador/AnadirUsuario.jsx";
import aDetalleUsuario from "../pages/administrador/DetalleUsuario.jsx";

import CodigoRegistro from "../pages/inicio/CodigoRegistro.jsx";
import CambiarContraseña from "../pages/cliente/CambiarContraseña.jsx";
import ReestablecerContraseña from "../pages/inicio/ReestablecerContraseña.jsx";
import DetalleNotificacion from "../pages/trabajador/detalleNotificacion.jsx";
import MotivoSuspensionBaja from "../pages/administrador/motivoSuspensionBaja.jsx";

//Objetos de vistas:
export const vistasCliente = {
  solicitarReembolso: SolicitarReembolso, solicitudRealizada: SolicitudRealizada, CategoriasSinGarantia,
  ProcesandoPago, falloPago: FalloPago, CambioMetodoPagoCheckout: CambioMetodoPago,
  Reprogramacion,
  CambioMetodoPago,
  CodigoRegistro,
  CambiarContrasena: CambiarContraseña,
  ReestablecerContrasena: ReestablecerContraseña,
  AnadirSugerencia: cAnadirSugerencia,
  AgradecimientoSugerencia: cAgradecimientoSugerencia,
  Acceso: iAcceso,
  Bienvenida: iBienvenida,
  IniciarSesion: iIniciarSesion,
  Registro: iRegistro,
  Categoria: cCategoria,
  DetallePedido: cDetallePedido,
  DetalleReembolso: cDetalleReembolso,
  MiSesion: cMiSesion,
  MisPagos: cMisPagos,
  MisPedidos: cMisPedidos,
  MisReembolsos: cMisReembolsos,
  Principal: cPrincipal,
  Producto: cProducto,
  Productos: cProductos,
  Carrito: cCarrito,
  PedidoRealizado: cPedidoRealizado,
};

export const vistasTrabajador = {
  CategoriasSinGarantia: tCategoriasSinGarantia,
  NuevoAbastecimiento,
  AnadirCategoria: tAnadirCategoria,
  AnadirProducto: tAnadirProducto,
  Categoria: tCategoria,
  DetallePedido: tDetallePedido,
  DetalleReembolso: tDetalleReembolso,
  FinalizarPedido: tFinalizarPedido,
  Historial: tHistorial,
  detalle_movimiento: DetalleMovimiento,
  Informes: tInformes,
  Inventario: tInventario,
  Panel: tPanel,
  EventosPago: tEventosPago,
  Notificaciones: tNotificaciones,
  DetalleNotificacion,
  Pedidos: tPedidos,
  Producto: tProducto,
  Reembolsos: tReembolsos,
  Carrito: tCarrito,
};

export const vistasAdministrador = {
  MotivoSuspensionBaja,
  Sugerencias: aSugerencias,
  Panel: aPanel,
  Usuarios: aUsuarios,
  AnadirUsuario: aAnadirUsuario,
  DetalleUsuario: aDetalleUsuario,
};
