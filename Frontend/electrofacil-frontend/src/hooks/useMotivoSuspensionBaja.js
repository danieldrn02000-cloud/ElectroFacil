import { useRef, useState } from "react";

// Los datos del formulario se envían solo al continuar; cancelar no modifica al usuario.
export function useMotivoSuspensionBaja(accion, usuario, tipo) {
  const [error, setError] = useState("");
  const [enviando, setEnviando] = useState(false);
  const enCurso = useRef(false);
  
  async function enviar(evento) {
    evento.preventDefault();
    
    if (enCurso.current) return;
    const datos = new FormData(evento.currentTarget);
    const motivo = String(datos.get("motivo") ?? "").trim();
    
    if (!motivo || motivo.length > 2000) { setError("Escribe un motivo de hasta 2000 caracteres."); return; }
    enCurso.current = true; setEnviando(true); setError("");
    
    try {
      await accion("confirmar-restriccion-usuario", { registro: usuario.registro, accion: tipo, motivo,
        ...(tipo === "suspender" ? { dias: Number(datos.get("dias")) } : {}) });
    } catch (fallo) { setError(fallo.message || "No se pudo aplicar la suspensión o baja."); }
    finally { enCurso.current = false; setEnviando(false); }
  }
  return { error, enviando, enviar };
}
