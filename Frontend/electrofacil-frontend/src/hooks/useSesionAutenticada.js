import { useCallback, useEffect, useRef, useState } from "react";
import { obtenerMiSesion } from "../services/sesiones.js";
import { confirmarSesion, observarSesionPerdida, obtenerVersionSesion } from "../services/eventosSesion.js";
import { esPaginaPublica } from "../app/rutas.js";

//aqui se coordina quien está autenticado y cooridna las redirecciones de acceso
export function useSesionAutenticada(ruta, navegar) {
  // Recuperar identidad desde la cookie HttpOnly, no desde datos del navegador.
  const [sesion, setSesion] = useState(null);  //datos publicos de la sesión y del usuario autenticado
  const [usuario, setUsuario] = useState(null); //perfil recuperado
  const [restaurada, setRestaurada] = useState(false);
  const rutaComprobada = useRef(null);
  const comprobacion = useRef(null);
  const comprobar = useCallback(() => {
    const version = obtenerVersionSesion();
    if (comprobacion.current?.version === version) return comprobacion.current.promesa;
    const actual = { version };
    actual.promesa = obtenerMiSesion({ requiereSesion: true })
      .catch(() => { /* Un 401 invalida la sesión; un fallo de red no la revoca. */ })
      .finally(() => { if (comprobacion.current === actual) comprobacion.current = null; });
    comprobacion.current = actual;
    return actual.promesa;
  }, []);

  const invalidarSesion = useCallback(() => {
    setSesion(null);
    setUsuario(null);
  }, []);

  // Las peticiones protegidas comunican un 401 sin acoplar el transporte a React.
  useEffect(() => observarSesionPerdida(() => {
    invalidarSesion();
    navegar("Bienvenida", null, true);
  }), [invalidarSesion, navegar]);

  // Restauración inicial en segundo plano desde la cookie del servidor.
  useEffect(() => {
    const controlador = new AbortController();
    const version = obtenerVersionSesion();
    obtenerMiSesion({ signal: controlador.signal })
      .then((perfil) => {
        if (controlador.signal.aborted || version !== obtenerVersionSesion()) return;
        confirmarSesion();
        setUsuario(perfil);  //carga el perfil recuperado
        setSesion({ ...perfil, usuario_registro: perfil.registro });
      })
      .catch(() => {
        if (controlador.signal.aborted || version !== obtenerVersionSesion()) return;
        // No revocar la cookie: un fallo de conexión no significa que haya vencido.
        invalidarSesion();
      })
      .finally(() => {
        if (!controlador.signal.aborted) setRestaurada(true);
      });
    return () => controlador.abort();
  }, [invalidarSesion]);

  // Comprobar una vez por navegación, también Atrás/Adelante; sin sondeo de tiempo.
  useEffect(() => {
    if (rutaComprobada.current === ruta) return;
    rutaComprobada.current = ruta;
  
    if (!restaurada || !sesion) return;
    comprobar();
  }, [ruta, restaurada, sesion, comprobar]);

  // También los botones locales y los formularios con Enter verifican la sesión.
  // No hay intervalos; botón y navegación simultáneos comparten la misma petición.
  useEffect(() => {
    if (!restaurada || !sesion) return;
    const click = (evento) => {
      if (evento.target?.closest?.('button, [role="button"], input[type="submit"], input[type="button"]')) comprobar();
    };
    document.addEventListener('click', click, true);
    document.addEventListener('submit', comprobar, true);
    return () => {
      document.removeEventListener('click', click, true);
      document.removeEventListener('submit', comprobar, true);
    };
  }, [restaurada, sesion, comprobar]);

  // La URL permanece disponible mientras se recupera la identidad inicial.
  const publica = esPaginaPublica(ruta.pagina);
  const codigoAdministrativo = ruta.pagina === "CodigoRegistro" && ruta.flujo === "alta" && sesion?.rol === "administrador";
  
  useEffect(() => {
    if (!restaurada) return;
  
    if (sesion && publica && !codigoAdministrativo) {
      navegar(sesion.rol === "cliente" ? "Principal" : "Panel", null, true);
    } else if (!sesion && !publica) {
      // Reemplazar la entrada evita regresar a una pantalla privada después de expirar.
      navegar("Bienvenida", null, true);
    }
  }, [restaurada, sesion, publica, codigoAdministrativo, navegar]);

  return { sesion, setSesion, usuario, setUsuario, invalidarSesion };
}
