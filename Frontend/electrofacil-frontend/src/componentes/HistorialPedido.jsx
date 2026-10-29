import { formatearFecha } from "../utils/formatearFecha.js";

// Eventos reales asociados al pedido seleccionado, con autor y fecha de registro.
export default function HistorialPedido({ eventos = [] }) {
  return (
    <section>
      <h2>Historial del pedido</h2>

      <div className="lista" tabIndex={0} aria-label="Historial del pedido">
        {eventos.map((e) => (
          <article className="tarjeta-registro" key={e.id}>
            <strong>{e.tipo_evento}</strong>
            <p>{formatearFecha(e.creado_en)}</p>
            <p>Responsable: {e.usuario_id}</p>
          </article>
        ))}
        
        {!eventos.length && <p>No hay eventos registrados.</p>}
      </div>
    </section>
  );
}
