import Boton from "../../componentes/Boton.jsx";
import { nombreEvento, colorEvento } from "../../utils/eventosInventario.js";
import React, { useState } from "react";
import { Campo } from "../../componentes/componentes.jsx";
import { formatearFecha } from "../../utils/formatearFecha.js";
export default function Historial({ movimientos, navegar }) {
  const [evento, setEvento] = useState("");
  const [fecha, setFecha] = useState("");
  const eventos = [...new Set(movimientos.map((m) => m.evento))].sort();
  const visibles = movimientos.filter(
    (m) => (!evento || m.evento === evento) && (!fecha || m.fecha === fecha),
  );
  return (
    <>
      <h1>Historial de movimientos de inventario</h1>
      <div className="encabezado">
        <label>
          Evento
          <select
            aria-label="Evento"
            value={evento}
            onChange={(e) => setEvento(e.target.value)}
          >
            <option value="">Todos</option>
            {eventos.map((tipo) => (
              <option key={tipo} value={tipo}>
                {nombreEvento(tipo)}
              </option>
            ))}
          </select>
        </label>
        <Campo
          titulo="Fecha"
          type="date"
          value={fecha}
          onChange={(e) => setFecha(e.target.value)}
        />
      </div>
      <div
        className="lista"
        tabIndex={0}
        role="region"
        aria-label="Movimientos de inventario"
      >
        {visibles.map((m) => (
          <article key={m.id} className="movimiento-resumen">
            <h2>
              <time dateTime={m.creado_en}>{formatearFecha(m.creado_en)}</time>
            </h2>
            <div className="movimiento-tarjeta">
              <div>
                <p >ID: #{m.id}</p>
                <strong className={colorEvento(m.evento)}>
                  {nombreEvento(m.evento)}
                </strong>
              </div>
              <Boton
                className="boton-detalle-movimiento"
                onClick={() => navegar("detalle_movimiento", m)}
              >
                Ver detalles
              </Boton>
            </div>
          </article>
        ))}
        {!visibles.length && <p>No hay movimientos para estos filtros.</p>}
      </div>
    </>
  );
}
