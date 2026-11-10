import { useEffect, useRef, useState } from "react";
import Boton from "../Boton.jsx";

// Cancelar solo después de una confirmación explícita; Escape y Regresar conservan el pedido.
export default function ConfirmarCancelacion({ confirmar, cerrar }) {
  const dialogo = useRef(null);
  const bloqueo = useRef(false);
  const [ocupado, setOcupado] = useState(false);
  const [error, setError] = useState("");
  
  useEffect(() => {
    const d = dialogo.current;
    d.showModal();
    return () => d.close();
  }, []);
  
  async function cancelar() {
    if (bloqueo.current) return;
  
    bloqueo.current = true;
    setOcupado(true);
    setError("");
  
    try {
      await confirmar();
      cerrar();
    } catch (fallo) {
      setError(fallo.message || "No se pudo cancelar el pedido.");
    } finally {
      bloqueo.current = false;
      setOcupado(false);
    }
  }
  return (
    <dialog
      ref={dialogo}
      className="confirmar-cancelacion"
      aria-labelledby="titulo-cancelacion"
      onCancel={(e) => {
        e.preventDefault();
        if (!bloqueo.current) cerrar();
      }}
    >
      <h1 id="titulo-cancelacion">
        ¿Estás seguro de <span>cancelar</span> tu pedido?
      </h1>
      <p>Esta acción no se puede deshacer.</p>
      <p>Si ya pagaste, el pago quedará pendiente de reembolso.</p>
      {error && (
        <p role="alert" className="error-formulario">
          {error}
        </p>
      )}
      <Boton
        className="cancelacion-regresar"
        disabled={ocupado}
        onClick={cerrar}
      >
        REGRESAR
      </Boton>
      <Boton
        className="cancelacion-confirmar"
        cargando={ocupado}
        disabled={ocupado}
        onClick={cancelar}
      >
        Cancelar pedido
      </Boton>
    </dialog>
  );
}
