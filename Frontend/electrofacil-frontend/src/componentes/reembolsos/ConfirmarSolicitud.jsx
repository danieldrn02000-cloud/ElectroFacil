import { useEffect, useRef, useState } from "react";
import Boton from "../Boton.jsx";

// getRandomValues funciona también en las pruebas HTTP de la red local.
function nuevaClave() {
  const bytes = crypto.getRandomValues(new Uint8Array(16));
  bytes[6] = (bytes[6] & 15) | 64;
  bytes[8] = (bytes[8] & 63) | 128;
  const h = [...bytes].map((b) => b.toString(16).padStart(2, "0")).join("");
  return `${h.slice(0, 8)}-${h.slice(8, 12)}-${h.slice(12, 16)}-${h.slice(16, 20)}-${h.slice(20)}`;
}

// Motivo e identidad de operación se conservan durante los reintentos de la misma solicitud.
export default function ConfirmarSolicitud({
  detalle,
  pedido,
  accion,
  cerrar,
}) {
  const dialogo = useRef(null);
  const bloqueo = useRef(false);
  const [motivo, setMotivo] = useState("");
  const [error, setError] = useState("");
  const [enviando, setEnviando] = useState(false);
  const [clave] = useState(nuevaClave);

  useEffect(() => {
    const d = dialogo.current;
    d.showModal();
    return () => d.close();
  }, []);

  async function enviar(e) {
    e.preventDefault();
    if (bloqueo.current) return;
    bloqueo.current = true;
    
    setEnviando(true);
    setError("");
    try {
      await accion("solicitar-reembolso", {
        pedido_id: pedido.id,
        detalle_id: detalle.id,
        motivo: motivo.trim(),
        clave_idempotencia: clave,
      });
      cerrar();
    } catch (e) {
      setError(e.message);
    } finally {
      bloqueo.current = false;
      setEnviando(false);
    }
  }

  return (
    <dialog
      ref={dialogo}
      className="confirmar-solicitud-reembolso"
      aria-labelledby="titulo-solicitud"
      onCancel={(e) => {
        e.preventDefault();
        if (!bloqueo.current) cerrar();
      }}
    >
      <h1 id="titulo-solicitud">
        ¿Estás seguro de iniciar una solicitud de reembolso?
      </h1>
      <h2>Nombre del producto: {detalle.nombre}</h2>
      <form onSubmit={enviar}>
        <label>
          Ingresa el motivo:
          <textarea
            required
            minLength={10}
            maxLength={2000}
            value={motivo}
            disabled={enviando}
            onChange={(e) => setMotivo(e.target.value)}
          />
        </label>
        
        {error && (
          <p role="alert" className="error-formulario">
            {error}
          </p>
        )}
        
        <Boton
          type="submit"
          className="reembolso-amarillo"
          cargando={enviando}
          disabled={enviando || motivo.trim().length < 10}
        >
          Enviar
        </Boton>
      </form>
      
      <Boton
        className="reembolso-cancelar"
        disabled={enviando}
        onClick={cerrar}
      >
        Cancelar
      </Boton>
    </dialog>
  );
}
