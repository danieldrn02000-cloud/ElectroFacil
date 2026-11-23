import { useId } from 'react';
import { escalaHorizontal } from '../utils/informeSemanal.js';

// Barras React de altura dinámica: cada fila conserva números legibles y acceso por teclado.
export default function GraficaHorizontal({ titulo, descripcion, filas, series }) {
  const id = useId();
  const { limite, marcas } = escalaHorizontal(filas.flatMap((fila) => series.map((serie) => fila[serie.clave])));
  return (
    <figure className="informe-grafica" aria-labelledby={id}>
      <figcaption id={id}><h2>{titulo}</h2><p>{descripcion}</p></figcaption>
      <ul className="informe-leyenda" aria-label="Series de la gráfica">
        {series.map((s) => <li key={s.clave}><i style={{ background: s.color }} aria-hidden="true" />{s.nombre}</li>)}
      </ul>
      {!filas.length ? <p className="informe-vacio">No hay categorías registradas.</p> : <>
        <div className="grafica-eje" aria-hidden="true"><span />
          <div>{marcas.map((m) => <span key={m} style={{ left: `${m / limite * 100}%` }}>{m}</span>)}</div>
        </div>
        <ol className="grafica-filas">
          {filas.map((fila) => <li key={fila.id} className="grafica-fila">
            <span className="grafica-etiqueta">{fila.etiqueta}</span>
            <div className="grafica-grupo">
              {series.map((s) => {
                const valor = fila[s.clave];
                if (valor == null) return null;
                return <div className="grafica-serie" key={s.clave}>
                  <span className="grafica-nombre-serie">{s.nombre}: </span>
                  <div className="grafica-pista" aria-hidden="true">
                    <div className="grafica-barra" style={{ width: `${valor / limite * 100}%`, background: s.color }} />
                  </div>
                  <span className="grafica-valor">{valor}</span>
                </div>;
              })}
            </div>
          </li>)}
        </ol>
      </>}
    </figure>
  );
}
