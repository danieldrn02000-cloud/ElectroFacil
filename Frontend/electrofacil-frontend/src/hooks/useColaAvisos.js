import { useCallback, useState } from "react";

//se utiliza en app.jsx
// Una sola banda flotante; los nuevos mensajes se añaden al final y nunca sustituyen al visible.
export function useColaAvisos(identidad) {
  const [estado, setEstado] = useState({ identidad, avisos: [] });
  const agregar = useCallback(
    (aviso) =>
      setEstado((anterior) => {
        const avisos = anterior.identidad === identidad ? anterior.avisos : [];
        if (avisos.some((a) => a.id === aviso.id)) return anterior;
        return { identidad, avisos: [...avisos, aviso] };
      }),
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
    actual: estado.identidad === identidad ? estado.avisos[0] : null,
    agregar,
    cerrar,
    retirarGrupo,
  };
}
