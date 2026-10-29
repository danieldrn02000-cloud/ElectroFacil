import { useRef } from "react";
import { guardarCategoria, guardarProducto, eliminarCategoria, eliminarProducto } from "../services/catalogo.js";

// Coordinación de escrituras: servicios, actualización de lecturas y navegación posterior.
export const esAccionCatalogo = (nombre) => ["guardar-categoria", "guardar-producto", "eliminar-categoria", "eliminar-producto"].includes(nombre);

export function useAccionesCatalogo({ rol, actualizarCatalogo, navegar, aviso }) {
  const enCurso = useRef(false);
  return async function gestionar(nombre, datos) {
    if (!["trabajador", "administrador"].includes(rol)) throw new Error("Solo el personal puede administrar el catálogo.");
    if (enCurso.current) return;
    const categoria = nombre.endsWith("categoria");
    const eliminar = nombre.startsWith("eliminar");
    if (eliminar && !window.confirm(`¿Eliminar ${categoria ? "la categoría" : "el producto"} «${datos.nombre}»? Se desactivará sin borrar su historial.`)) return;
    enCurso.current = true;
    try {
      const resultado = eliminar
        ? await (categoria ? eliminarCategoria(datos.id) : eliminarProducto(datos.id))
        : await (categoria ? guardarCategoria(datos) : guardarProducto(datos));
      actualizarCatalogo();
      navegar(eliminar ? "Inventario" : categoria ? "Categoria" : "Producto", eliminar ? null : resultado, true);
      aviso(eliminar ? "Registro desactivado." : "Cambios guardados.");
      return resultado;
    } finally {
      enCurso.current = false;
    }
  };
}
