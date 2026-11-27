import { useCallback, useEffect, useState } from "react";
import { avisoYaMostrado, guardarAvisoMostrado } from "../utils/avisosMostrados.js";

//se utiliza en app.jsx
// Una sola banda flotante; los nuevos mensajes se añaden al final y nunca sustituyen al visible.
export function useColaAvisos(identidad) {
  const [estado, setEstado] = useState({ identidad, avisos: [] });
  const actual = estado.identidad === identidad ? estado.avisos[0] : null;

  useEffect(() => {
    if (actual) guardarAvisoMostrado(identidad, actual);
  }, [identidad, actual]);

  const agregar = useCallback(
    (aviso) => {
      if (avisoYaMostrado(identidad, aviso)) return;
      setEstado((anterior) => {
        const avisos = anterior.identidad === identidad ? anterior.avisos : [];
        if (avisos.some((a) => a.id === aviso.id)) return anterior;
        return { identidad, avisos: [...avisos, aviso] };
      });
    },
    [identidad],
  );
  
  const cerrar = useCallback(
    () =>
      setEstado((anterior) =>
        anterior.identidad === identidad
          ? { ...anterior, avisos: anterior.avisos.slice(1) }
          : anterior,
      ),
    [identidad],
  );

  const retirarGrupo = useCallback(
    (grupo) =>
      setEstado((anterior) =>
        anterior.identidad === identidad
          ? {
              ...anterior,
              avisos: anterior.avisos.filter((a) => a.grupo !== grupo),
            }
          : anterior,
      ),
    [identidad],
  );
  
  return {
    actual,
    agregar,
    cerrar,
    retirarGrupo,
  };
}
