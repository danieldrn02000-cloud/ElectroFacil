import { useCallback, useEffect, useState } from "react";
import { obtenerMiSesion } from "../services/sesiones.js";
import { esPaginaPublica } from "../app/rutas.js";

//aqui se coordina quien está autenticado y cooridna las redirecciones de acceso
export function useSesionAutenticada(ruta, navegar) {
  // Recuperar identidad desde la cookie HttpOnly, no desde datos del navegador.
  const [sesion, setSesion] = useState(null);  //datos publicos de la sesión y del usuario autenticado
  const [usuario, setUsuario] = useState(null); //perfil recuperado
  const [comprobacion, setComprobacion] = useState(null);
  const invalidarSesion = useCallback(() => {
    setSesion(null);
    setUsuario(null);
  }, []);

  useEffect(() => {
    const controlador = new AbortController();
    // Cada navegación, incluso entre categorías o con Atrás/Adelante, consulta al backend.
    obtenerMiSesion({ signal: controlador.signal })
      .then((perfil) => {
        if (controlador.signal.aborted) return;

        setUsuario(perfil);  //carga el perfil recuperado
        // Conservar la identidad evita recargar categorías por cada renovación de actividad.
        // Las fechas y los demás datos actualizados del perfil permanecen en usuario.
        setSesion((anterior) => {
          if (anterior?.usuario_registro === perfil.registro && anterior.rol === perfil.rol && anterior.tipo_sesion === perfil.tipo_sesion) return anterior;
          return { ...perfil, usuario_registro: perfil.registro };
        });
        setComprobacion({ ruta });
      })
      .catch(() => {
        if (controlador.signal.aborted) return;  
        // Si no se puede recuperar la sesión, retirar la identidad local sin mostrar error.
        // No revocar la cookie: un fallo de conexión no significa que haya vencido.
        invalidarSesion();
        setComprobacion({ ruta });
      });
    return () => controlador.abort();
  }, [ruta, invalidarSesion]);

  // La comprobación anterior no autoriza una nueva ruta mientras llega su respuesta.
  const restaurando = comprobacion?.ruta !== ruta; //indica que todavia se esta comprobando la sesion

  // No renderizar contenido privado antes de comprobar la sesión.
  const publica = esPaginaPublica(ruta.pagina);
  // Una comprobación fallida permite las páginas públicas, pero no el contenido privado.
  const redirigiendo = !restaurando && (sesion ? publica : !publica);

  // Reemplazar la entrada evita regresar a una pantalla privada después de expirar.
  useEffect(() => {
    if (!redirigiendo) return;
    navegar(sesion ? (sesion.rol === "cliente" ? "Principal" : "Panel") : "Bienvenida", null, true);
  }, [redirigiendo, sesion, navegar]);

  return { sesion, setSesion, usuario, setUsuario, restaurando, redirigiendo, invalidarSesion };
}
