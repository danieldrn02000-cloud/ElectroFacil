import { useEffect, useRef, useState } from "react";
import Boton from "../Boton.jsx";

// Aprobar genera la autorización; el efectivo se registra después al validar el código.
export default function DecisionSolicitud({
  solicitud,
  decision,
  accion,
  cerrar,
}) {
  const dialogo = useRef(null),
    bloqueo = useRef(false);
  const [motivo, setMotivo] = useState("");
  const [enviando, setEnviando] = useState(false),
    [error, setError] = useState("");
  const denegar = decision === "denegado";
  const efectivo = !denegar && solicitud.metodo_devolucion === "efectivo";
  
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
      await accion("decidir-reembolso", {
        id: solicitud.id,
        decision,
        motivo: motivo.trim(),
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
      className="confirmar-solicitud-reembolso decision-reembolso"
      ref={dialogo}
      aria-labelledby="decision-reembolso-titulo"
      onCancel={(e) => {
        e.preventDefault();
        if (!bloqueo.current) cerrar();
      }}
    >
      <h2 id="decision-reembolso-titulo">
        {denegar
          ? "Escribe el motivo del rechazo de la solicitud de reembolso"
          : "Aceptar solicitud de reembolso"}
      </h2>
      
      <form onSubmit={enviar}>
        {denegar ? (
          <label>
            Motivo del rechazo
            <textarea
              required
              minLength={10}
              maxLength={2000}
              value={motivo}
              disabled={enviando}
              onChange={(e) => setMotivo(e.target.value)}
            />
          </label>
        ) : efectivo ? (
          <p>
            Se aprobará la solicitud por ${solicitud.total.toFixed(2)} MXN y se
            enviará al cliente su código de seis dígitos para cobrar en mostrador.
            La entrega del efectivo se registrará al finalizar con ese código.
          </p>
        ) : (
          <p>
            Se aprobará la solicitud. La devolución en línea con Mercado Pago se
            implementará más adelante y quedará pendiente; esta acción todavía
            no devuelve dinero.
          </p>
        )}
        
        {error && (
          <p className="error-formulario" role="alert">
            {error}
          </p>
        )}
        <Boton
          type="submit"
          cargando={enviando}
          disabled={
            enviando ||
            (denegar && motivo.trim().length < 10)
          }
        >
          
          {denegar ? "Continuar" : "Aprobar solicitud"}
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
