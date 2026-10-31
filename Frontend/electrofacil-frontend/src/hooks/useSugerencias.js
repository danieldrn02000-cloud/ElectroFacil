import { useEffect, useState } from "react";
import { obtenerSugerencias } from "../services/sugerencias.js";

// Cada filtro identifica su respuesta; abortar evita mostrar resultados de un día anterior.
export function useSugerencias() {
  const [filtro, setFiltro] = useState({ fecha: "", pagina: 0 });
  const [revision, setRevision] = useState(0);
  const [resultado, setResultado] = useState(null);
  const { fecha, pagina } = filtro;
  const clave = `${fecha}|${pagina}|${revision}`;

  useEffect(() => {
    const controlador = new AbortController();
    obtenerSugerencias({ fecha, desplazamiento: pagina * 20, signal: controlador.signal })
      .then((datos) => {
        if (!controlador.signal.aborted) setResultado({ clave, ...datos, error: null });
      })
      .catch((error) => {
        if (!controlador.signal.aborted) setResultado({ clave, filas: [], hayMas: false, error });
      });
    return () => controlador.abort();
  }, [fecha, pagina, revision, clave]);

  const actual = resultado?.clave === clave ? resultado : null;
  return {
    fecha, pagina, filas: actual?.filas ?? [], hayMas: actual?.hayMas ?? false,
    cargando: !actual, error: actual?.error,
    setFecha: (valor) => setFiltro({ fecha: valor, pagina: 0 }),
    anterior: () => setFiltro((valor) => ({ ...valor, pagina: Math.max(0, valor.pagina - 1) })),
    siguiente: () => setFiltro((valor) => ({ ...valor, pagina: valor.pagina + 1 })),
    reintentar: () => setRevision((valor) => valor + 1),
  };
}
