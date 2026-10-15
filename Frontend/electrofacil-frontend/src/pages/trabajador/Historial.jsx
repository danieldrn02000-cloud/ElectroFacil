import React, { useState } from "react";
import { Campo } from "../../componentes/componentes.jsx";
export default function Historial({ movimientos }) {
const [evento, setEvento] = useState("");
const [fecha, setFecha] = useState("");
    return (
        <>
        <h1>Historial de movimientos de inventario</h1>
        <div className="encabezado">
            <label>
            Evento
            <select value={evento} onChange={(e) => setEvento(e.target.value)}>
                <option value="">Todos</option>
                <option value="pedido">pedido</option>
                <option value="ajuste">ajuste</option>
            </select>
            </label>
            <Campo
            titulo="Fecha"
            type="date"
            value={fecha}
            onChange={(e) => setFecha(e.target.value)}
            />
        </div>
        <div className="lista">
            {movimientos
            .filter(
                (m) =>
                (!evento || m.evento === evento) &&
                (!fecha || m.fecha.startsWith(fecha)),
            )
            .map((m) => (
                <article key={m.id} className="fila">
                <div className="identificador">#{m.id}</div>
                <div>
                    <strong>{m.fecha}</strong>
                    <p>Delta físico: {m.fisico}</p>
                    <p>Delta reservado: {m.reservado}</p>
                </div>
                <div>
                    <p>Id del pedido: {m.pedido}</p>
                    <p>Cantidad anterior: {m.anterior}</p>
                    <p>Cantidad actual: {m.actual}</p>
                </div>
                </article>
            ))}
        </div>
        </>
    );
}
