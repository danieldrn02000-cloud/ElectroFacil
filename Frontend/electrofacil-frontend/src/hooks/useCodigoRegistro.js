import { useEffect, useRef, useState } from "react";
import { obtenerRegistroPendiente, reenviarCodigo } from "../services/usuarios.js";

// Solo estado de presentación: la contraseña y el código esperado permanecen en el backend.
export function useCodigoRegistro(accion) {
  const [pendiente, setPendiente] = useState(null);
  const [codigo, setCodigo] = useState("");
  const [error, setError] = useState("");
  const [cargando, setCargando] = useState(true);
  const [validando, setValidando] = useState(false);
  const [reenviando, setReenviando] = useState(false);
  const [ahora, setAhora] = useState(Date.now);
  const enCurso = useRef(false);

  useEffect(() => {
    const controlador = new AbortController();

    //obtiene el registro pendiente del backend, que incluye el correo y la fecha de reenvío
    obtenerRegistroPendiente(controlador.signal).then((datos) => {
      if (!controlador.signal.aborted) {
        setPendiente(datos);
        if (datos.enviado === false) setError(datos.mensaje);
      }
    }).catch((fallo) => {
      if (!controlador.signal.aborted) setError(fallo.message);
    }).finally(() => { if (!controlador.signal.aborted) setCargando(false); });
    return () => controlador.abort();
  }, []);

  const limite = new Date(pendiente?.reenviar_en ?? 0).getTime();
  const segundos = Math.max(0, Math.ceil((limite - ahora) / 1000));

  useEffect(() => {
    if (!limite || limite <= Date.now()) return;
    const intervalo = setInterval(() => setAhora(Date.now()), 1000);
    return () => clearInterval(intervalo);
  }, [limite]);

  async function enviar(evento) {
    evento.preventDefault();
    if (enCurso.current) return;
    //valida que el código tenga 6 dígitos
    if (!/^[0-9]{6}$/.test(codigo)) { setError("Ingresa los seis dígitos del código."); return; }
    enCurso.current = true; setValidando(true); setError("");

    // El backend valida el código y la contraseña, y devuelve un token de sesión si es correcto.
    try { await accion("confirmar-registro", { codigo }); }
    catch (fallo) { setError(fallo.message || "No se pudo validar el código."); }
    finally { enCurso.current = false; setValidando(false); }
  }


  async function reenviar() {
    if (enCurso.current || segundos > 0) return;
    enCurso.current = true; setReenviando(true); setError("");
  
    try {
      const datos = await reenviarCodigo(); setPendiente(datos); setCodigo(""); setAhora(Date.now());
      if (!datos.enviado) setError(datos.mensaje);
    } catch (fallo) { setError(fallo.message || "No se pudo reenviar el código."); }
    finally { enCurso.current = false; setReenviando(false); }
  }
  return { pendiente, codigo, setCodigo, error, cargando, validando, reenviando, segundos, enviar, reenviar };
}
