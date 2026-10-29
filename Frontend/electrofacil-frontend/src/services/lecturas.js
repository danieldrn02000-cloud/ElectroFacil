import { peticion } from "./clienteHttp.js";

// Transporte de colecciones: recorrer todas las páginas antes de aplicar filtros visuales.
export async function listarLectura(recurso, { signal } = {}) {
  const filas = [];
  const limite = 100;

  for (let desplazamiento = 0; ; desplazamiento += limite) {
    const pagina = await peticion(
      `/lecturas/${recurso}?limite=${limite}&desplazamiento=${desplazamiento}`,
      { signal, cache: "no-store" },
      "No se pudieron cargar los datos.",
    );

    if (!Array.isArray(pagina))
      throw new Error("El servidor no devolvió una colección válida.");

    filas.push(...pagina); //asigna el mismo valor de arreglo
    if (pagina.length < limite) return filas;
  }
}
