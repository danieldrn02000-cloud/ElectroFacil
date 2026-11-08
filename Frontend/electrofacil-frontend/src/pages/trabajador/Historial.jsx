import React, { useState } from "react";
import { Campo } from "../../componentes/componentes.jsx";
import { formatearFecha } from "../../utils/formatearFecha.js";
export default function Historial({ movimientos }) {
const [evento, setEvento] = useState("");
const [fecha, setFecha] = useState("");
const eventos = [...new Set(movimientos.map((m) => m.evento))].sort();
const visibles = movimientos.filter((m) => (!evento || m.evento === evento) && (!fecha || m.fecha === fecha));
    return (
        <>
        <h1>Historial de movimientos de inventario</h1>
        <div className="encabezado">
            <label>
            Evento
            <select aria-label="Evento" value={evento} onChange={(e) => setEvento(e.target.value)}>
                <option value="">Todos</option>
                {eventos.map((tipo) => <option key={tipo} value={tipo}>{tipo}</option>)}
            </select>
            </label>
            <Campo
            titulo="Fecha"
            type="date"
            value={fecha}
            onChange={(e) => setFecha(e.target.value)}
            />
        </div>
        <div className="lista" tabIndex={0} role="region" aria-label="Movimientos de inventario">
            {visibles
            .map((m) => (
                <article key={m.id} className="fila">
                <div className="identificador">#{m.id}</div>
                <div>
                    <strong><time dateTime={m.creado_en}>{formatearFecha(m.creado_en)}</time></strong>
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
            {!visibles.length && <p>No hay movimientos para estos filtros.</p>}
        </div>
        </>
    );
}
