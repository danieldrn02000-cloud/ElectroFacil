import { useEffect } from "react";
import { comprobarVigenciaSesion } from "../services/sesiones.js";


// Sin spinners ni cambios de identidad: el cliente HTTP comunica únicamente los 401 reales.
export function useVigenciaSesion(sesion) {
  useEffect(() => {
    if (!sesion) return;

    const controlador = new AbortController();
    let comprobando = false;
    
    async function comprobar() {
      //visibility state puede ser "visible", "hidden", "prerender" o "unloaded"; solo nos interesa el primer caso
      //hidden significa que la pestaña está minimizada o en segundo plano, y no se puede mostrar un aviso al usuario
      if (comprobando || document.visibilityState === "hidden") return;
      comprobando = true;
    
      try { await comprobarVigenciaSesion(controlador.signal); }
      catch { /* Un fallo de red no significa que se haya revocado la sesión. */ }
      finally { comprobando = false; }
    }
    
    const intervalo = setInterval(comprobar, 10000);// Cada 10 segundos, aunque la pestaña esté en segundo plano.
    //focus se dispara al abrir la pestaña, al restaurar la ventana y al cambiar de pestaña a la nuestra
    window.addEventListener("focus", comprobar); 
    //visibilitychange se dispara al minimizar la ventana, al cambiar de pestaña y al restaurar la ventana
    document.addEventListener("visibilitychange", comprobar); 
    
    return () => {
      controlador.abort(); clearInterval(intervalo);
      window.removeEventListener("focus", comprobar);
      document.removeEventListener("visibilitychange", comprobar);
    };
  }, [sesion]);
}
