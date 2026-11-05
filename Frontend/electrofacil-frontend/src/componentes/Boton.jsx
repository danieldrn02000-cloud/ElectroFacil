import { useRef, useState } from "react";

// Estado real de una promesa o envío externo, sin temporizadores ni esperas artificiales.
export default function Boton({
  onClick,
  children,
  disabled,
  textoCargando,
  cargando = false,
  ...props
}) {
  const [pendiente, setPendiente] = useState(false);
  const [error, setError] = useState("");
  const ocupado = useRef(false);
  const procesando = pendiente || cargando || props["aria-busy"] === true;
  const etiqueta =
    typeof children === "string" ? children.trim().toLowerCase() : "";
  const peligro =
    /^(eliminar|cancelar|cerrar sesi|dar de baja|suspender|denegar|quitar)/.test(
      etiqueta,
    );
  const principal =
    /^(añadir|nuevo|enviar|guardar|continuar|marcar|aceptar|registr|iniciar)/.test(
      etiqueta,
    );
  const espera = etiqueta.startsWith("cerrar sesi")
    ? "Cerrando sesión..."
    : etiqueta.startsWith("eliminar")
      ? "Eliminando..."
      : etiqueta.startsWith("reintentar")
        ? "Reintentando..."
        : "Procesando...";

  async function pulsar(evento) {
    if (ocupado.current || disabled || procesando) return;
    ocupado.current = true;
    setError("");
    try {
      const resultado = onClick?.(evento);

      if (resultado && typeof resultado.then === "function") {
        setPendiente(true);
        await resultado;
      }
    } catch (fallo) {
      setError(fallo.message || "No se pudo completar la operación.");
    } finally {
      ocupado.current = false;
      setPendiente(false);
    }
  }
  return (
    <>
      <button
        {...props}
        onClick={onClick ? pulsar : undefined}
        disabled={disabled || procesando}
        aria-busy={procesando}
        data-pendiente={procesando || undefined}
        data-destructivo={
          /^(cancelar|eliminar|quitar)/.test(etiqueta) || undefined
        }
        data-tono={peligro ? "peligro" : principal ? "principal" : undefined}
      >
        {procesando && <span className="spinner-boton" aria-hidden="true" />}
        {pendiente ? textoCargando || espera : children}
      </button>
      {error && (
        <span className="error-formulario" role="alert">
          {error}
        </span>
      )}
    </>
  );
}
