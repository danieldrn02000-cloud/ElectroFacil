import { useEffect, useState } from "react";
import { obtenerRecoleccion } from "../services/pedidos.js";

// Los códigos se mantienen solo en memoria; la vista solo recibe los del estado actual del pedido.
export function useRecoleccionPedido(pedido, habilitado = true) {
  const [resultado, setResultado] = useState(null);
  const disponible = habilitado &&
    pedido.fecha_programada &&
    ["pendiente", "listo", "prorroga"].includes(pedido.estado);
  const clave = disponible ? `${pedido.id}:${pedido.estado}` : null;
  
  useEffect(() => {
    if (!clave) return;
    const controlador = new AbortController();
  
    obtenerRecoleccion(pedido.id, controlador.signal)
      .then((datos) => {
        if (!controlador.signal.aborted) setResultado({ clave, datos });
      })
      .catch((error) => {
        if (!controlador.signal.aborted)
          setResultado({ clave, error: error.message });
      });
    return () => controlador.abort();
  }, [clave, pedido.id]);
  const actual = clave && resultado?.clave === clave ? resultado : null;
  
  return {
    recoleccion: actual?.datos,
    errorRecoleccion: actual?.error,
    cargandoRecoleccion: Boolean(clave && !actual),
  };
}
