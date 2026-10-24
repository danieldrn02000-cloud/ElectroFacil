import { useEffect, useState } from "react";
import { obtenerMiSesion } from "../services/sesiones.js";

export function useMiSesion(invalidarSesion) {
  // Estado de consulta independiente de la página y de los datos de demostración.
  const [perfil, setPerfil] = useState(null);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState(null);
  const [revision, setRevision] = useState(0);

  useEffect(() => {
    const controlador = new AbortController();

    // Cancelar al salir evita mostrar resultados de una consulta anterior.
    // signal: permite que se cancele la peticion de una consulta, si el usuario sale de la pantalla.
    obtenerMiSesion({ signal: controlador.signal })
      .then((datos) => {
        if (!datos) throw new Error("El servidor no devolvió los datos de tu sesión.");
        if (!controlador.signal.aborted) setPerfil(datos);
      })
      .catch((fallo) => {
        if (!controlador.signal.aborted) {
          setError(fallo);
          if (fallo.status === 401) invalidarSesion?.();
        }
      })
      .finally(() => {
        if (!controlador.signal.aborted) setCargando(false);
      });

    return () => controlador.abort();
  }, [revision, invalidarSesion]);

  function reintentar() {
    setCargando(true);
    setError(null);
    setPerfil(null);
    setRevision((valor) => valor + 1);
  }

  return { perfil, cargando, error, reintentar };
}
