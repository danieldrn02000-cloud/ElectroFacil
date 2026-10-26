import { useEffect, useState } from "react";
import { obtenerCategorias } from "../services/categorias.js";

export function useCategorias(sesion) {
  // Identificar la consulta evita presentar datos de una sesión o reintento anterior.
  const [resultado, setResultado] = useState(null);
  const [revision, setRevision] = useState(0);

  useEffect(() => {
    if (!sesion) return;
    const controlador = new AbortController();

    // No usar datos anteriores como respaldo si la consulta falla o se cancela.
    obtenerCategorias({ signal: controlador.signal })
      .then((categorias) => {
        if (!controlador.signal.aborted) setResultado({ sesion, revision, categorias, error: null });
      })
      .catch((error) => {
        if (!controlador.signal.aborted) setResultado({ sesion, revision, categorias: [], error });
      });
    return () => controlador.abort();
  }, [sesion, revision]);

  // Un arreglo vacío significa ausencia de datos; no contiene registros de ejemplo.
  const actual = sesion && resultado?.sesion === sesion && resultado.revision === revision ? resultado : null;
  return {
    categorias: actual?.categorias ?? [],
    cargandoCategorias: Boolean(sesion && !actual),
    errorCategorias: actual?.error ?? null,
    reintentarCategorias: () => setRevision((valor) => valor + 1),
  };
}
