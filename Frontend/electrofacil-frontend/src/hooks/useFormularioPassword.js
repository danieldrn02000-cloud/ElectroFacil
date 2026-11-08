import { useEffect, useRef, useState } from "react";
import { obtenerAutorizacion } from "../services/cuentas.js";
import { validarContrasena } from "../utils/validarContrasena.js";

// La prueba de recuperación se guarda en cookie HttpOnly, nunca en estado ni en la URL.
export function useFormularioPassword(accion, restablecer = false) {
  const [error, setError] = useState("");
  const [enviando, setEnviando] = useState(false);
  const [autorizacion, setAutorizacion] = useState({ cargando: restablecer, valida: !restablecer });
  const enCurso = useRef(false);
  
  useEffect(() => {
    if (!restablecer) return;
    const controlador = new AbortController();
    
    //se manda el codigo al usuario
    obtenerAutorizacion(controlador.signal).then(() => {
      if (!controlador.signal.aborted) setAutorizacion({ cargando: false, valida: true });
    }).catch((fallo) => {
      if (!controlador.signal.aborted) { setError(fallo.message); setAutorizacion({ cargando: false, valida: false }); }
    });
    return () => controlador.abort();
  }, [restablecer]);
  
  async function enviar(evento) {
    evento.preventDefault();
    if (enCurso.current || !autorizacion.valida) return;
    
    const datos = Object.fromEntries(new FormData(evento.currentTarget)); //obtiene datos del formulario
    if (datos.nueva !== datos.confirmar) { setError("Las contraseñas no coinciden."); return; } //corrobora que coincidan las contraseñas
    
    //validación de contraseña, si hay error se muestra
    const fallo = validarContrasena(datos.nueva);
    if (fallo) { setError(fallo); return; }
    enCurso.current = true; setEnviando(true); setError("");
    
    //envia accion dependiendo del estado de reestablecer, si se reestablece se envia un correo al usuario
    try { await accion(restablecer ? "restablecer-contrasena" : "guardar-contrasena", datos); }
    //atrapa errores y/o finaliza la opcion
    catch (fallo) { setError(fallo.message || "No se pudo actualizar la contraseña."); }
    finally { enCurso.current = false; setEnviando(false); }
  }
  return { error, enviando, enviar, cargando: autorizacion.cargando, autorizada: autorizacion.valida };
}
