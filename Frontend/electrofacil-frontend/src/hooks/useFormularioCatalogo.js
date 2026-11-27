import { useRef, useState } from "react";
import { prepararCatalogo } from "../utils/validarCatalogo.js";

// Estado y validación del formulario, independientes de la distribución de sus campos.
export function useFormularioCatalogo(tipo, seleccion, accion) {
  const [error, setError] = useState("");
  const [enviando, setEnviando] = useState(false);
  const enCurso = useRef(false);
  const idGuardado = useRef(seleccion?.id);

  async function enviar(evento) {
    evento.preventDefault();

    if (enCurso.current) return;
    setError("");
    
    enCurso.current = true;
    setEnviando(true);
    
    try {
      const datos = Object.fromEntries(new FormData(evento.currentTarget)); //obtiene entradas del fomularoi
      const preparados = prepararCatalogo(tipo, datos, idGuardado.current);
      // Un reintento después de crear una categoría conserva su estado activo predeterminado.
      if (tipo === "categoria" && !seleccion?.id && idGuardado.current) preparados.activa = true;
      await accion(`guardar-${tipo}`, preparados);
      
    } catch (fallo) {
      if (fallo.productoGuardado)
        idGuardado.current = fallo.productoGuardado.id;
      setError(fallo.message || "No se pudieron guardar los cambios.");
    } finally {
      enCurso.current = false;
      setEnviando(false);
    }
  }
  return { error, enviando, enviar };
}
