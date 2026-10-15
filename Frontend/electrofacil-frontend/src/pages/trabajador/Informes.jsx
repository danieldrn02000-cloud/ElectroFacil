import React, { useState } from "react";
import { Campo } from "../../componentes/componentes.jsx";
export default function Informes({ informes = [] }) {
    const [tipo, setTipo] = useState("semanal");
    const [fecha, setFecha] = useState("");
    const [desde, setDesde] = useState("");
    const [hasta, setHasta] = useState("");
    const informe = informes.find(
        (i) =>
        i.tipo === tipo &&
        (!fecha || i.fecha === fecha) &&
        (!desde || i.desde >= desde) &&
        (!hasta || i.hasta <= hasta),
    );
    return (
        <>
        <div className="encabezado">
            <h1>Informe</h1>
            <select
            aria-label="Tipo de informe"
            value={tipo}
            onChange={(e) => setTipo(e.target.value)}
            >
            <option value="semanal">SEMANAL</option>
            <option value="mensual">MENSUAL</option>
            </select>
        </div>
        <div className="encabezado">
            <Campo
            titulo="Fecha de creación"
            type="date"
            value={fecha}
            onChange={(e) => setFecha(e.target.value)}
            />
            <Campo
            titulo="Periodo desde"
            type="date"
            max={hasta || undefined}
            value={desde}
            onChange={(e) => setDesde(e.target.value)}
            />
            <span>a</span>
            <Campo
            titulo="Periodo hasta"
            type="date"
            min={desde || undefined}
            value={hasta}
            onChange={(e) => setHasta(e.target.value)}
            />
        </div>
        {informe ? (
            <iframe className="pdf" title="PDF del informe" src={informe.url} />
        ) : (
            <div className="pdf vacio">PDF — Sin informe cargado</div>
        )}
        </>
    );
}
