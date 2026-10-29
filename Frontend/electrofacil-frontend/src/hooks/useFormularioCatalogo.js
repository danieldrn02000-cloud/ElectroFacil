import { useRef, useState } from "react";
import { prepararCatalogo } from "../utils/validarCatalogo.js";

// Estado y validación del formulario, independientes de la distribución de sus campos.
export function useFormularioCatalogo(tipo, seleccion, accion) {
  const [error, setError] = useState("");
  const [enviando, setEnviando] = useState(false);
  const enCurso = useRef(false);

  async function enviar(evento) {
    evento.preventDefault();
    if (enCurso.current) return;
    setError("");
    enCurso.current = true;
    setEnviando(true);
    try {
      const datos = Object.fromEntries(new FormData(evento.currentTarget));
      await accion(`guardar-${tipo}`, prepararCatalogo(tipo, datos, seleccion?.id));
    } catch (fallo) {
      setError(fallo.message || "No se pudieron guardar los cambios.");
    } finally {
      enCurso.current = false;
      setEnviando(false);
    }
  }
  return { error, enviando, enviar };
}
