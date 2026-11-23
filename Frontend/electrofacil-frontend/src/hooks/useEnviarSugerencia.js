import { useRef, useState } from "react";
import { enviarSugerencia } from "../services/sugerencias.js";

// Validación, bloqueo de doble envío y navegación solo tras confirmar el guardado.
export function useEnviarSugerencia(navegar) {
  const [opinion, setOpinion] = useState("");
  const [error, setError] = useState("");
  const [tonoError, setTonoError] = useState('');
  const [enviando, setEnviando] = useState(false);
  const enCurso = useRef(false);

  async function enviar(evento) {
    evento.preventDefault();
    if (enCurso.current) return;
    setTonoError('');
    
    const texto = opinion.trim();
    if (!texto) { setError("Escribe tu opinión antes de enviarla."); return; }
    
    if (texto.length > 5000) { setError("La opinión admite hasta 5000 caracteres."); return; }
    enCurso.current = true;
    setEnviando(true);
    setError("");
    
    try {
      await enviarSugerencia(texto);
      navegar("AgradecimientoSugerencia", null, true);
    } catch (fallo) {
      setTonoError(fallo.tono === 'peligro' ? 'peligro' : '');
      setError(fallo.message || "No se pudo enviar tu sugerencia.");
    } finally {
      enCurso.current = false;
      setEnviando(false);
    }
  }
  return { opinion, setOpinion, error, tonoError, enviando, enviar };
}
