import { useEffect } from "react";
import { comprobarVigenciaSesion } from "../services/sesiones.js";


// Sin spinners ni cambios de identidad: el cliente HTTP comunica únicamente los 401 reales.
export function useVigenciaSesion(sesion) {
  useEffect(() => {
    if (!sesion) return;
    const controlador = new AbortController();
    let comprobando = false;
    async function comprobar() {
      if (comprobando || document.visibilityState === "hidden") return;
      comprobando = true;
      try { await comprobarVigenciaSesion(controlador.signal); }
      catch { /* Un fallo de red no significa que se haya revocado la sesión. */ }
      finally { comprobando = false; }
    }
    const intervalo = setInterval(comprobar, 15000);
    window.addEventListener("focus", comprobar);
    document.addEventListener("visibilitychange", comprobar);
    return () => {
      controlador.abort(); clearInterval(intervalo);
      window.removeEventListener("focus", comprobar);
      document.removeEventListener("visibilitychange", comprobar);
    };
  }, [sesion]);
}
