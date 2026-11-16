import { listarLectura } from "./lecturas.js";
import { peticion } from "./clienteHttp.js";

// Lecturas del catálogo y del único carrito activo de la identidad autenticada.
export const obtenerProductos = (opciones) => listarLectura("productos", opciones);
export const obtenerCarritos = (opciones) => listarLectura("carritos", opciones);
export const obtenerItemsCarrito = (opciones) => listarLectura("items", opciones);
export const obtenerMovimientos = (opciones) => listarLectura("movimientos", opciones);
export const obtenerFranjas = (opciones) => listarLectura("franjas", opciones);

// Escrituras de catálogo: la identidad y los permisos se comprueban en el backend.
export async function guardarCategoria({ id, nombre, activa, icono }) {
  const datos = id == null ? { nombre } : { nombre, activa };
  const categoria = await peticion(
    id == null ? "/categorias/" : `/categorias/${id}`,
    {
      method: id == null ? "POST" : "PATCH",
      body: JSON.stringify(datos),
    },
    "No se pudo guardar la categoría.",
  );
  if (!icono) return categoria;
  try {
    const cuerpo = new FormData(); cuerpo.append("icono", icono);
    return await peticion(`/categorias/${categoria.id}/icono`, { method: "POST", body: cuerpo }, "No se pudo guardar el icono.");
  } catch (error) {
    error.productoGuardado = categoria;
    error.message = `La categoría se guardó, pero su icono no se actualizó. ${error.message} Vuelve a guardar para reintentar.`;
    throw error;
  }
}

export async function guardarProducto({
  id,
  nombre,
  precio,
  categoria_id,
  stock_fisico,
  stock_referencia,
  descripcion,
  valor,
  activo,
  imagen,
  documento,
}) {
  // Los campos viajan como JSON y la única imagen se envía después como multipart.
  const datos = {
    nombre,
    precio,
    categoria_id,
    stock_fisico,
    stock_referencia,
    descripcion,
    valor,
  };
  if (id != null) datos.activo = activo;
  
  let producto = await peticion(
    id == null ? "/productos/" : `/productos/${id}`,
    {
      method: id == null ? "POST" : "PATCH",
      body: JSON.stringify(datos),
    },
    "No se pudo guardar el producto.",
  );
  if (!imagen && !documento) return producto;
  try {
    if (imagen) producto = await guardarImagenProducto(producto.id, imagen);
    if (documento) producto = await guardarDocumentoProducto(producto.id, documento);
    return producto;
  } catch (error) {
    // Permite reintentar los archivos mediante PATCH sin crear otro producto.
    error.productoGuardado = producto;
    error.message = `El producto se guardó, pero no se completó la carga de sus archivos. ${error.message} Puedes volver a guardar para reintentar.`;
    throw error;
  }
}

// Un solo campo, sin listas ni multiple: sustituye la referencia actual del producto.
export function guardarImagenProducto(id, imagen) {
  const cuerpo = new FormData();
  cuerpo.append("imagen", imagen);
  return peticion(`/productos/${id}/imagen`, {
    method: "POST", body: cuerpo,
  }, "No se pudo guardar la imagen.");
}

// El backend valida el PDF y genera la referencia; no enviar una URL manual en JSON.
export function guardarDocumentoProducto(id, documento) {
  const cuerpo = new FormData();
  cuerpo.append("documento", documento);
  return peticion(`/productos/${id}/documento`, {
    method: "POST", body: cuerpo,
  }, "No se pudo guardar el documento técnico.");
}

export const eliminarCategoria = (id) => peticion(`/categorias/${id}`, { method: "DELETE" }, "No se pudo eliminar la categoría.");
export const eliminarProducto = (id) => peticion(`/productos/${id}`, { method: "DELETE" }, "No se pudo eliminar el producto.");

// Un movimiento ajusta existencias e historial conjuntamente; la clave permite reintentar.
export const registrarAbastecimiento = (datos) => peticion("/inventario/abastecimientos", { method: "POST", body: JSON.stringify(datos) });
