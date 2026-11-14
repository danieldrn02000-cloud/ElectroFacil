import Boton from '../../componentes/Boton.jsx';
import { etiquetaReembolso } from '../../utils/estadosReembolso.js';

// Las solicitudes llegan del servidor ordenadas de más reciente a más antigua.
export default function MisReembolsos({ reembolsos = [], navegar }) {
  return (
    <section>
      <h1>Mis reembolsos</h1>
      {reembolsos.map(r => (
        <article className="reembolso-resumen" key={r.id}>
          <div className="reembolso-fecha-estado">
            <strong>{r.fechaCompleta}</strong>
            <strong className={`reembolso-estado reembolso-${r.estado}`}>{etiquetaReembolso(r.estado)}</strong>
          </div>
          <div className="reembolso-tarjeta">
            <div><p>ID: #{r.id}</p><p>Producto: {r.detalles[0]?.nombre ?? 'Solicitud anterior sin producto registrado'}</p><p>Total: ${r.total.toFixed(2)}</p></div>
            <Boton className="reembolso-amarillo" onClick={() => navegar('DetalleReembolso', r)}>Detalles del reembolso</Boton>
          </div>
        </article>
      ))}
      {!reembolsos.length && <p>No hay solicitudes de reembolso.</p>}
    </section>
  );
}
