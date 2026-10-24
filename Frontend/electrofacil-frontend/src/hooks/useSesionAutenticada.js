import { useCallback, useEffect, useState } from "react";
import { obtenerMiSesion } from "../services/sesiones.js";
import { esPaginaPublica } from "../app/rutas.js";

export function useSesionAutenticada(pagina, navegar) {
  // Recuperar identidad desde la cookie HttpOnly, no desde datos del navegador.
  const [sesion, setSesion] = useState(null);
  const [usuario, setUsuario] = useState(null);
  const [restaurando, setRestaurando] = useState(true);
  const [errorRestauracion, setErrorRestauracion] = useState(null);
  const invalidarSesion = useCallback(() => {
    setSesion(null);
    setUsuario(null);
  }, []);

  useEffect(() => {
    const controlador = new AbortController();
    obtenerMiSesion({ signal: controlador.signal })
      .then((perfil) => {
        if (controlador.signal.aborted) return;
        setUsuario(perfil);
        setSesion({ ...perfil, usuario_registro: perfil.registro });
      })
      .catch((error) => {
        if (controlador.signal.aborted) return;
        if (error.status === 401) invalidarSesion();
        else setErrorRestauracion(error);
      })
      .finally(() => {
        if (!controlador.signal.aborted) setRestaurando(false);
      });
    return () => controlador.abort();
  }, [invalidarSesion]);

  // No renderizar contenido privado antes de comprobar la sesión.
  const publica = esPaginaPublica(pagina);
  const redirigiendo = !restaurando && !errorRestauracion && (sesion ? publica : !publica);
  useEffect(() => {
    if (!redirigiendo) return;
    navegar(sesion ? (sesion.rol === "cliente" ? "Principal" : "Panel") : "IniciarSesion", null, true);
  }, [redirigiendo, sesion, navegar]);

  return { sesion, setSesion, usuario, setUsuario, restaurando, errorRestauracion, redirigiendo, invalidarSesion };
}
