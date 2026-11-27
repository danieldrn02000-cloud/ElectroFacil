import { useState } from "react";
import Boton from "../../componentes/Boton.jsx";
import ListaReembolsos from "../../componentes/reembolsos/ListaReembolsos.jsx";
import EncabezadoReembolsos from "../../componentes/reembolsos/EncabezadoReembolsos.jsx";
import { etiquetaReembolso } from "../../utils/estadosReembolso.js";

// Orden cronológico estable y filtros sobre las solicitudes, sin cambiar su estado.
export default function Reembolsos({ reembolsos = [], navegar }) {
  const [fecha, setFecha] = useState("");
  const [estado, setEstado] = useState("");
  const items = reembolsos
    .filter(
      (r) => (!fecha || r.fecha === fecha) && (!estado || r.estado === estado),
    )
    .sort(
      (a, b) => new Date(b.creado_en) - new Date(a.creado_en) || b.id - a.id,
    );
  
  return (
    <section className="reembolsos-personal">
      <EncabezadoReembolsos personal />
      <div className="reembolsos-filtros">
        <label>
          Fecha
          <input
            type="date"
            aria-label="Fecha"
            value={fecha}
            onChange={(e) => setFecha(e.target.value)}
          />
        </label>
        <label>
          Estado
          <select
            aria-label="Estado"
            className={`reembolso-estado reembolso-${estado}`}
            value={estado}
            onChange={(e) => setEstado(e.target.value)}
          >
            <option value="">Todos</option>
            {["pendiente", "aprobado", "cancelado", "denegado"].map((e) => (
              <option
                className={`reembolso-estado reembolso-${e}`}
                key={e}
                value={e}
              >
                {etiquetaReembolso(e)}
              </option>
            ))}
          </select>
        </label>
        <Boton onClick={() => navegar("CategoriasSinGarantia")}>
          Categorías sin garantía
        </Boton>
      </div>
      <ListaReembolsos reembolsos={items} navegar={navegar} personal />
    </section>
  );
}
