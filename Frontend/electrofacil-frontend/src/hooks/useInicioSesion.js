import { useRef, useState } from "react";
import { useIntentosInicioSesion } from "./useIntentosInicioSesion.js";

// Estado y envío del formulario; la página se ocupa únicamente de presentarlo.
export function useInicioSesion(accion) {
  const [error, setError] = useState("");
  const [enviando, setEnviando] = useState(false);
  const [recuperando, setRecuperando] = useState(false);
  const enCurso = useRef(false);
  const intentos = useIntentosInicioSesion();

  async function enviar(evento) {
    evento.preventDefault();
    if (enCurso.current || intentos.estaBloqueado()) return;
    const datos = new FormData(evento.currentTarget);
    const registro = String(datos.get("registro") ?? "").trim();
    setError("");

    // El registro del personal no está sujeto a los ocho dígitos del cliente.
    if (
      !/^[0-9]+$/.test(registro) ||
      !Number.isSafeInteger(Number(registro)) ||
      Number(registro) <= 0
    ) {
      setError("Introduce un registro válido, formado únicamente por números.");
      return;
    }

    enCurso.current = true;
    setEnviando(true);
    try {
      await accion("iniciar-sesion", {
        usuario_registro: Number(registro),
        password: String(datos.get("password") ?? ""),
      });
      intentos.reiniciar();
    } catch (error) {
      // Solo los rechazos de credenciales cuentan; red, 422 y 500 no consumen intentos.
      if (error.status === 401) intentos.registrarFallo();
      setError(error.message || "No se pudo iniciar sesión.");
    } finally {
      enCurso.current = false;
      setEnviando(false);
    }
  }

  // Recuperar usa el registro del formulario y no requiere conocer la contraseña.
  async function recuperar(evento) {
    if (enCurso.current) return;
    const registro = String(new FormData(evento.currentTarget.form).get("registro") ?? "").trim();

    if (!/^[0-9]+$/.test(registro) || Number(registro) <= 0 || Number(registro) > 2147483647) {
      setError("Escribe tu registro para enviar el código al correo asociado a tu cuenta."); return;
    }
    
    enCurso.current = true; setEnviando(true); setRecuperando(true); setError("");
    try { await accion("recuperar-contrasena", { registro: Number(registro) }); }
    catch (fallo) { setError(fallo.message || "No se pudo solicitar el código de recuperación."); }
    finally { enCurso.current = false; setEnviando(false); setRecuperando(false); }
  }

  return { error, enviando, recuperando, enviar, recuperar, ...intentos };
}
