import { useRef, useState } from "react";

// Estado y envío del formulario; la página se ocupa únicamente de presentarlo.
export function useInicioSesion(accion, rol) {
  const [error, setError] = useState("");
  const [enviando, setEnviando] = useState(false);
  const enCurso = useRef(false);

  async function enviar(evento) {
    evento.preventDefault();
    if (enCurso.current) return;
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
        tipo_sesion: datos.has("temporal")
          ? "temporal"
          : rol === "cliente"
            ? "cliente"
            : "personal",
      });
    } catch (error) {
      setError(error.message || "No se pudo iniciar sesión.");
    } finally {
      enCurso.current = false;
      setEnviando(false);
    }
  }

  return { error, enviando, enviar };
}
