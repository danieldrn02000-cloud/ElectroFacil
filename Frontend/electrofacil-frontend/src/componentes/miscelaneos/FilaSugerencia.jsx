import Boton from "../Boton.jsx";
import { useEffect, useRef, useState } from "react";
import { formatearFecha } from "../../utils/formatearFecha.js";

// Medir el desbordamiento real para ofrecer «Ver más» solo cuando el texto no cabe.
export default function FilaSugerencia({ sugerencia }) {
  const texto = useRef(null);
  const [expandida, setExpandida] = useState(false);
  const [desborda, setDesborda] = useState(false);
  useEffect(() => {
    const observador = new ResizeObserver(() => {
      if (!expandida && texto.current)
        setDesborda(texto.current.scrollHeight > texto.current.clientHeight + 1);
    });
    observador.observe(texto.current);
    return () => observador.disconnect();
  }, [expandida, sugerencia.opinion]);

  const id = `opinion-sugerencia-${sugerencia.id}`;
  return <article className="sugerencia-fila">
    <header><h2>Fecha: <time dateTime={sugerencia.fecha}>{formatearFecha(sugerencia.fecha)}</time></h2><span>Opinión:</span></header>
    <div className="sugerencia-opinion">
      <p ref={texto} id={id} className={expandida ? "" : "sugerencia-resumen"}>{sugerencia.opinion}</p>
      {desborda && <Boton type="button" className="sugerencia-ver-mas" aria-expanded={expandida}
        aria-controls={id} onClick={() => setExpandida((valor) => !valor)}>{expandida ? "Ver menos" : "Ver más"}</Boton>}
    </div>
  </article>;
}
