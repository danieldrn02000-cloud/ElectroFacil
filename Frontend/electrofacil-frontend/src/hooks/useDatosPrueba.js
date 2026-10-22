import { useState } from "react";
import {
  categoriasIniciales,
  productosIniciales,
  pedidosIniciales,
  reembolsosIniciales,
  usuariosIniciales,
  movimientosIniciales,
} from "../mocks/datos.js";

export function useDatosPrueba() {
  // Datos de los módulos todavía pendientes de conexión.
  // Cada instancia obtiene copias independientes, incluidos los detalles anidados.
  const [categorias, setCategorias] = useState(() => structuredClone(categoriasIniciales));
  const [productos, setProductos] = useState(() => structuredClone(productosIniciales));
  const [pedidos, setPedidos] = useState(() => structuredClone(pedidosIniciales));
  const [reembolsos, setReembolsos] = useState(() => structuredClone(reembolsosIniciales));
  const [usuarios, setUsuarios] = useState(() => structuredClone(usuariosIniciales));

  // Carritos de demostración: no representan todavía el carrito persistido.
  const [carritoCliente, setCarritoCliente] = useState([]);
  const [carritoTrabajador, setCarritoTrabajador] = useState([]);

  //movimientos de prueba
  const [movimientos] = useState(() => structuredClone(movimientosIniciales));

  // Contrato compartido con App y useAccion; no incluye credenciales ni sesión real.
  return {
    categorias, setCategorias, productos, setProductos,
    pedidos, setPedidos, reembolsos, setReembolsos, usuarios, setUsuarios,
    carritoCliente, setCarritoCliente, carritoTrabajador, setCarritoTrabajador,
    movimientos,
  };
}
