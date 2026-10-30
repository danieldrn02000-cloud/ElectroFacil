import { listarLectura } from "./lecturas.js";
import { peticion } from "./clienteHttp.js";

// Lecturas del catálogo y del único carrito activo de la identidad autenticada.
export const obtenerProductos = (opciones) => listarLectura("productos", opciones);
export const obtenerCarritos = (opciones) => listarLectura("carritos", opciones);
export const obtenerItemsCarrito = (opciones) => listarLectura("items", opciones);
export const obtenerMovimientos = (opciones) => listarLectura("movimientos", opciones);
export const obtenerFranjas = (opciones) => listarLectura("franjas", opciones);

// Escrituras de catálogo: la identidad y los permisos se comprueban en el backend.
export function guardarCategoria({ id, nombre, activa }) {
  const datos = id == null ? { nombre } : { nombre, activa };
  return peticion(
    id == null ? "/categorias/" : `/categorias/${id}`,
    {
      method: id == null ? "POST" : "PATCH",
      body: JSON.stringify(datos),
    },
    "No se pudo guardar la categoría.",
  );
}

export async function guardarProducto({
  id,
  nombre,
  precio,
  categoria_id,
  stock_fisico,
  porcentaje_escasez,
  descripcion,
  doc_tecnico_url,
  activo,
  imagen,
}) {
  // Los campos viajan como JSON y la única imagen se envía después como multipart.
  const datos = {
    nombre,
    precio,
    categoria_id,
    stock_fisico,
    porcentaje_escasez,
    descripcion,
    doc_tecnico_url,
  };
  if (id != null) datos.activo = activo;
  const producto = await peticion(
    id == null ? "/productos/" : `/productos/${id}`,
    {
      method: id == null ? "POST" : "PATCH",
      body: JSON.stringify(datos),
    },
    "No se pudo guardar el producto.",
  );
  if (!imagen) return producto;
  try {
    return await guardarImagenProducto(producto.id, imagen);
  } catch (error) {
    // Permite reintentar la imagen mediante PATCH sin crear otro producto.
    error.productoGuardado = producto;
    error.message = `El producto se guardó, pero su imagen no se actualizó. ${error.message} Puedes volver a guardar para reintentar.`;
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

export const eliminarCategoria = (id) => peticion(`/categorias/${id}`, { method: "DELETE" }, "No se pudo eliminar la categoría.");
export const eliminarProducto = (id) => peticion(`/productos/${id}`, { method: "DELETE" }, "No se pudo eliminar el producto.");
