import { useRef, useState } from "react";
import Boton from "../../componentes/Boton.jsx";
import HorarioRecoleccion from "../../componentes/HorarioRecoleccion.jsx";

// Reutiliza la agenda del carrito; el backend verifica de nuevo estado, cupo y reprogramación única.
export default function Reprogramacion({
  seleccion: pedido,
  accion,
  navegar,
  rol,
}) {
  const [fecha, setFecha] = useState("");
  const [enviando, setEnviando] = useState(false);
  const [error, setError] = useState("");
  const bloqueo = useRef(false);
  const permitido =
    rol === "cliente" &&
    ["pendiente", "listo", "prorroga"].includes(pedido.estado) &&
    !pedido.reprogramado_en;
  
    async function enviar(e) {
    //configuracion de envio
    e.preventDefault();
    if (bloqueo.current || !permitido || !fecha) return;
    bloqueo.current = true;
    setEnviando(true);
    setError("");
    //espera reprogramar-pedido
    try {
      await accion("reprogramar-pedido", { pedido, fecha_programada: fecha });
    } catch (fallo) {
      setError(fallo.message || "No se pudo reprogramar el pedido.");
    } finally {
      bloqueo.current = false;
      setEnviando(false);
    }
  }
  return (
    <section className="reprogramacion-pagina">
      <h1>Reprogramación de pedido</h1>
      <p>Si no puedes pasar por tu pedido, puedes reprogramarlo.</p>
      <p>
        Ten en cuenta que solo podrás reprogramar este pedido{" "}
        <strong>una vez</strong>.
      </p>
      <h2>Elige tu nuevo horario de recolección</h2>
      <form onSubmit={enviar} aria-busy={enviando}>
        <fieldset
          disabled={enviando || !permitido}
          className="agenda-reprogramacion"
        >
          <HorarioRecoleccion onChange={setFecha} />
        
        </fieldset>
        {error && (
          <p role="alert" className="error-formulario">
            {error}
          </p>
        )}
        {!permitido && (
          <p role="status">Este pedido ya no permite reprogramación.</p>
        )}
        
        <Boton
          type="submit"
          cargando={enviando}
          disabled={
            enviando ||
            !permitido ||
            !fecha ||
            Date.parse(fecha) === Date.parse(pedido.fecha_programada)
          }
        >
          Reprogramar pedido
        </Boton>
      </form>
      <Boton
        disabled={enviando}
        onClick={() => navegar("DetallePedido", pedido)}
      >
        Volver a detalles
      </Boton>
    </section>
  );
}
