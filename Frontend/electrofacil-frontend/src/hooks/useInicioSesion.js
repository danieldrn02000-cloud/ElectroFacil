import { useRef, useState } from "react";
import { useIntentosInicioSesion } from "./useIntentosInicioSesion.js";

// Estado y envío del formulario; la página se ocupa únicamente de presentarlo.
export function useInicioSesion(accion) {
  const [error, setError] = useState("");
  const [enviando, setEnviando] = useState(false);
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
        // La sesión normal la determina el backend usando el rol autenticado.
        tipo_sesion: datos.has("temporal") ? "temporal" : undefined,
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

  return { error, enviando, enviar, ...intentos };
}
