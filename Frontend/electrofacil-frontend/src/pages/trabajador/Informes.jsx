import { Campo } from "../../componentes/componentes.jsx";
import FilaInforme from "../../componentes/FilaInforme.jsx";
import { useFiltrosInformes } from "../../hooks/useFiltrosInformes.js";
export default function Informes({ informes = [] }) {
    const { tipo, setTipo, fecha, setFecha, desde, setDesde, hasta, setHasta, visibles } = useFiltrosInformes(informes);
    return (
        <section className="interfaz informes-pagina">
        {/* Título y selector alineados con las filas de resultados. */}
        <div className="encabezado informes-encabezado">
            <h1>Informe</h1>
            <select
            aria-label="Tipo de informe"
            value={tipo}
            onChange={(e) => setTipo(e.target.value)}
            >
            <option value="">SEMANAL / MENSUAL</option>
            <option value="semanal">SEMANAL</option>
            <option value="mensual">MENSUAL</option>
            </select>
        </div>
        <div className="informes-filtros">
            <Campo
            titulo="Fecha de creación"
            type="date"
            value={fecha}
            onChange={(e) => setFecha(e.target.value)}
            />
            <span className="periodo-titulo">Periodo</span>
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
        <div className="lista informes-lista" role="region" aria-label="Informes disponibles" tabIndex={0}>
          {visibles.map((informe) => <FilaInforme key={informe.id} informe={informe} />)}
          {!visibles.length && <p className="estado-lista">No hay informes para estos filtros.</p>}
        </div>
        </section>
    );
}
