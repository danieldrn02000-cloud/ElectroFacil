import { useEffect, useState, useCallback } from "react";
import { obtenerHorarios } from "../services/carrito.js";

// Horario del servidor: refrescar al entrar y al recuperar foco, sin sondeo periódico.
export function useHorariosRecoleccion(habilitado) {
  const [estado, setEstado] = useState(null);
  const [revision, setRevision] = useState(0);
  const refrescar = useCallback(() => setRevision((r) => r + 1), []);
  
  useEffect(() => {
    if (!habilitado) return;
    
    const controlador = new AbortController();
    obtenerHorarios({ signal: controlador.signal }).then((datos) => {
      if (!controlador.signal.aborted) setEstado({ datos, recibido: Date.now(), error: "", revision });
    }).catch((error) => {
      if (!controlador.signal.aborted) setEstado({ datos: null, error: error.message, revision });
    });
    
    return () => controlador.abort();
  }, [habilitado, revision]);
  
  useEffect(() => {
    if (!habilitado) return;
    
    window.addEventListener("focus", refrescar);
    return () => window.removeEventListener("focus", refrescar);
  }, [habilitado, refrescar]);
  return { datos: estado?.datos, recibido: estado?.recibido, error: estado?.error ?? "", cargando: estado?.revision !== revision, refrescar };
}
