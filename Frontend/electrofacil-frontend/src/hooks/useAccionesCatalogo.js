import { useRef } from "react";
import {
  registrarAbastecimiento,
  guardarCategoria,
  guardarProducto,
  eliminarCategoria,
  eliminarProducto,
} from "../services/catalogo.js";

// Coordinación de escrituras: servicios, actualización de lecturas y navegación posterior.
export const esAccionCatalogo = (nombre) =>
  [
    "guardar-abastecimiento",
    "guardar-categoria",
    "guardar-producto",
    "eliminar-categoria",
    "eliminar-producto",
  ].includes(nombre);

  //recibe rol, actualizar catalogo, navegar, aviso
export function useAccionesCatalogo({
  rol,
  actualizarCatalogo,
  navegar,
  aviso,
}) {
  const enCurso = useRef(false);

  return async function gestionar(nombre, datos) {
    //guardia 
    if (!["trabajador", "administrador"].includes(rol))
      throw new Error("Solo el personal puede administrar el catálogo.");

    //si esta en curso no regresa nada
    if (enCurso.current) return;

    //si el nombre termina con categoria o empieza con eliminar se guarda en las respectivs variables
    const categoria = nombre.endsWith("categoria");
    const eliminar = nombre.startsWith("eliminar");

    if (
      eliminar &&
      !window.confirm(
        `¿Eliminar ${categoria ? "la categoría" : "el producto"} «${datos.nombre}»? Se desactivará sin borrar su historial.`,
      )
    )
      return;

      //activa en curso
      enCurso.current = true;

    
    try {
      if (nombre === "guardar-abastecimiento") {
        const resultado = await registrarAbastecimiento(datos);
        actualizarCatalogo();
        navegar("Inventario", null, true);
        aviso("Movimiento de inventario registrado.");
        return resultado;
      }
      const resultado = eliminar
        ? await (categoria
            ? eliminarCategoria(datos.id)
            : eliminarProducto(datos.id))
        : await (categoria ? guardarCategoria(datos) : guardarProducto(datos));
      actualizarCatalogo();
    
      navegar(
        eliminar ? "Inventario" : categoria ? "Categoria" : "Producto",
        eliminar ? null : resultado,
        true,
      );
    
      aviso(eliminar ? "Registro desactivado." : "Cambios guardados.");
      return resultado;
    } finally {
      enCurso.current = false;
    }
  };
}
