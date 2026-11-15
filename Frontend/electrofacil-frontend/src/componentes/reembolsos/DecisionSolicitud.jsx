import { useEffect, useRef, useState } from "react";
import Boton from "../Boton.jsx";

// El registro en efectivo exige confirmar la entrega física; en línea no ejecuta dinero.
export default function DecisionSolicitud({
  solicitud,
  decision,
  accion,
  cerrar,
}) {
  const dialogo = useRef(null),
    bloqueo = useRef(false);
  const [motivo, setMotivo] = useState(""),
    [entregado, setEntregado] = useState(false);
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
        efectivo_entregado: efectivo && entregado,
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
          <>
            <p>
              Entrega al cliente ${solicitud.total.toFixed(2)} MXN en efectivo
              antes de confirmar.
            </p>
            <label className="confirmacion-efectivo">
              <input
                type="checkbox"
                required
                checked={entregado}
                disabled={enviando}
                onChange={(e) => setEntregado(e.target.checked)}
              />
              Confirmo que entregué el dinero en efectivo al cliente.
            </label>
          </>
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
            (denegar && motivo.trim().length < 10) ||
            (efectivo && !entregado)
          }
        >
          
          {denegar
            ? "Continuar"
            : efectivo
              ? "Aprobar y registrar devolución en efectivo"
              : "Aprobar solicitud"}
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
