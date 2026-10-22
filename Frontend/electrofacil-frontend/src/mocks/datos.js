// Datos ficticios para probar la interfaz; se reinician al recargar.
export const categoriasIniciales = Array.from({ length: 12 }, (_, i) => ({
  id: i + 1,
  nombre: `Catálogo ${i + 1}`,
}));

export const productosIniciales = Array.from({ length: 8 }, (_, i) => ({
  id: i + 1,
  categoria_id: 1,
  nombre: `Producto ${i + 1}`,
  precio: 25 + i * 10,
  valor: "10 kΩ",
  descripcion: "Descripción del producto de prueba",
  stock: 20,
  estado: "Disponible",
  imagen: "",
}));

export const pedidosIniciales = [1, 2].map((id) => ({
  id,
  fecha: "2026-10-12",
  estado: "pendiente",
  pago: "pendiente",
  metodo: "Físico",
  listo: "—",
  limite: "—",
  entregado: "—",
  detalles: [
    { id: 1, nombre: "Producto 1", cantidad: 2, subtotal: 50 },
    { id: 2, nombre: "Producto 2", cantidad: 1, subtotal: 35 },
  ],
  total: 85,
}));

export const reembolsosIniciales = [1, 2].map((id) => ({
  ...pedidosIniciales[id - 1],
  estado: "pendiente",
  motivo: "Motivo de prueba",
  aprobado: "—",
  reembolsado: "—",
}));

export const usuariosIniciales = [1, 2].map((id) => ({
  id,
  registro: `22300925${id}`,
  nombre: `Usuario ${id}`,
  correo: `a2230092${id}@ceti.mx`,
  fecha: "2026-10-12",
  sesion: "2026-10-12 08:00",
  cierra: "—",
  activo: true,
}));

//movimientos de prueba
export const movimientosIniciales = [1, 2].map((id) => ({
  id,
  evento: "pedido",
  fecha: "2026-10-13 10:00",
  fisico: 0,
  reservado: 2,
  pedido: id,
  anterior: 20,
  actual: 20,
}));
