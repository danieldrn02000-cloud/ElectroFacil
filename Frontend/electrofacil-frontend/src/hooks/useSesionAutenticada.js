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
    const controlador = new AbortController();
  
    obtenerMiSesion({ signal: controlador.signal, requiereSesion: true })
      .catch(() => { /* Los 401 los gestiona el cliente HTTP; un fallo de red conserva la identidad. */ });
    return () => controlador.abort();
  }, [ruta, restaurada, sesion]);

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
