import Boton from "./Boton.jsx";
import { formatearFecha } from "../utils/formatearFecha.js";

// Presentación de pagos y eventos normalizados por el adaptador de lectura.
export default function HistorialPagos({
  pagos = [],
  navegar,
  eventos = false,
}) {
  return (
    <section className="interfaz">
      <h1>{eventos ? "Eventos de pago" : "Mis pagos"}</h1>
      <div
        className="historial-tarjetas"
        tabIndex={0}
        role="region"
        aria-label="Registros consultados"
      >
        {pagos.map((p) => (
          <article className="tarjeta-registro" key={p.id}>
            <dl className="datos-ficha datos-dos-columnas">
              <div>
                <dt>Fecha del pago</dt>
                <dd>{formatearFecha(p.fecha)}</dd>
              </div>
              <div>
                <dt>Total</dt>
                <dd>${p.total ?? "—"}</dd>
              </div>
              <div>
                <dt>Estado</dt>
                <dd>{p.estado ?? "—"}</dd>
              </div>
              <div>
                <dt>{eventos ? "Acción" : "Aprobado el"}</dt>
                <dd>
                  {eventos ? (p.accion ?? "—") : formatearFecha(p.aprobado_en)}
                </dd>
              </div>
              <div>
                <dt>ID del pedido</dt>
                <dd>{p.pedido_id ?? "—"}</dd>
              </div>
              <div>
                <dt>ID del pago</dt>
                <dd>{p.pago_id ?? p.id}</dd>
              </div>
            </dl>
            <Boton
              disabled={p.pedido_id == null}
              onClick={() => navegar("DetallePedido", { id: p.pedido_id })}
            >
              Ver detalles del pedido
            </Boton>
          </article>
        ))}

        {!pagos.length && (
          <p className="estado-lista">
            {eventos ? "No hay eventos de pago para mostrar." : "No hay pagos para mostrar."}
          </p>
        )}
      </div>
    </section>
  );
}
