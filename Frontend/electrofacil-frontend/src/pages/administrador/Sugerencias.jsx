import Boton from "../../componentes/Boton.jsx";
import SkeletonPagina from "../../componentes/carga/SkeletonPagina.jsx";
import { Campo } from "../../componentes/componentes.jsx";
import FilaSugerencia from "../../componentes/miscelaneos/FilaSugerencia.jsx";
import { useSugerencias } from "../../hooks/useSugerencias.js";

// Consulta administrativa paginada: el filtro se aplica en el backend a todo el historial.
export default function Sugerencias() {
  const { fecha, setFecha, pagina, filas, hayMas, cargando, error, anterior, siguiente, reintentar } = useSugerencias();
  return <section className="sugerencias-pagina">
    <div className="encabezado">
      <h1>Historial de opiniones de usuarios</h1>
      <Campo titulo="Filtrar por fecha" type="date" value={fecha} onChange={(evento) => setFecha(evento.target.value)} />
      {fecha && <Boton type="button" onClick={() => setFecha("")}>Limpiar filtro</Boton>}
    </div>
    {cargando ? <SkeletonPagina soloFilas mensaje="Cargando sugerencias..." /> : error ? <div>
      <p role="alert" className="error-formulario">{error.message}</p><Boton onClick={reintentar}>Reintentar</Boton>
    </div> : <>
      <div className="sugerencias-lista" role="region" aria-label="Opiniones recibidas" tabIndex={0}>
        {filas.map((sugerencia) => <FilaSugerencia key={sugerencia.id} sugerencia={sugerencia} />)}
        {!filas.length && <p>No hay sugerencias para esta fecha.</p>}
      </div>
      <nav className="sugerencias-paginacion" aria-label="Páginas de sugerencias">
        <Boton type="button" onClick={anterior} disabled={pagina === 0}>Anterior</Boton>
        <span>Página {pagina + 1}</span>
        <Boton type="button" onClick={siguiente} disabled={!hayMas}>Siguiente</Boton>
      </nav>
    </>}
  </section>;
}
