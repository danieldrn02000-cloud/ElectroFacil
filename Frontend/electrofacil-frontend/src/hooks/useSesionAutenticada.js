import { useCallback, useEffect, useState } from "react";
import { obtenerMiSesion } from "../services/sesiones.js";
import { esPaginaPublica } from "../app/rutas.js";

//aqui se coordina quien está autenticado y cooridna las redirecciones de acceso
export function useSesionAutenticada(pagina, navegar) {
  // Recuperar identidad desde la cookie HttpOnly, no desde datos del navegador.
  const [sesion, setSesion] = useState(null);  //datos publicos de la sesión y del usuario autenticado
  const [usuario, setUsuario] = useState(null); //perfil recuperado
  const [restaurando, setRestaurando] = useState(true);  //indica que todavia se esta comprobando la sesion
  const [errorRestauracion, setErrorRestauracion] = useState(null);  //un fallo que impidio comprobar la sesión
  const invalidarSesion = useCallback(() => {
    setSesion(null);
    setUsuario(null);
  }, []);

  useEffect(() => {
    const controlador = new AbortController();
    obtenerMiSesion({ signal: controlador.signal })
      .then((perfil) => {
        if (controlador.signal.aborted) return;

        setUsuario(perfil);  //carga el perfil recuperado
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
  //se redirige y es true si no ha terminado la comprobacion y si no hay error
  const redirigiendo = !restaurando && !errorRestauracion && (sesion ? publica : !publica);

  //si no se est
  useEffect(() => {
    if (!redirigiendo) return;
    navegar(sesion ? (sesion.rol === "cliente" ? "Principal" : "Panel") : "IniciarSesion", null, true);
  }, [redirigiendo, sesion, navegar]);

  return { sesion, setSesion, usuario, setUsuario, restaurando, errorRestauracion, redirigiendo, invalidarSesion };
}
