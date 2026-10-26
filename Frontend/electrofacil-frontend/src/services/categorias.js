import { peticion } from "./clienteHttp.js";

// Lectura del catálogo: el backend responde listas paginadas, no un objeto contenedor.
const TAMANO_PAGINA = 100;

export async function obtenerCategorias({ signal } = {}) {
  const categorias = [];
  let desplazamiento = 0;

  // Recuperar todas las páginas sin crear categorías locales ni aplicar filtros nuevos.
  while (true) {
    const consulta = new URLSearchParams({ limite: TAMANO_PAGINA, desplazamiento });
    const pagina = await peticion(
      `/categorias/?${consulta}`,
      { signal, cache: "no-store" },
      "No se pudieron cargar las categorías.",
    );
    if (!Array.isArray(pagina)) throw new Error("El servidor no devolvió una lista de categorías válida.");
    categorias.push(...pagina);
    if (pagina.length < TAMANO_PAGINA) return categorias;
    desplazamiento += pagina.length;
  }
}
