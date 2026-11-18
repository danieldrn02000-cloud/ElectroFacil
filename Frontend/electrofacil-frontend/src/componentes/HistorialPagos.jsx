import Boton from "./Boton.jsx";
import { formatearFecha } from "../utils/formatearFecha.js";
import TarjetaConFecha from "./TarjetaConFecha.jsx";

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
          <TarjetaConFecha key={p.id} fecha={formatearFecha(p.fecha)} fechaIso={p.fecha}>
            <dl className="datos-ficha datos-dos-columnas">
              <div>
                <dt>Total</dt>
                <dd>${p.total ?? "—"}</dd>
              </div>
              <div>
                <dt>Estado del pago</dt>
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
                <dd>{eventos ? (p.pago_id ?? 'Sin pago registrado aún') : p.id}</dd>
              </div>
              {eventos && p.intento_checkout_id && <div><dt>Intento de pago</dt><dd>{p.intento_checkout_id}</dd></div>}
            </dl>
            <Boton
              disabled={p.pedido_id == null}
              onClick={() => navegar("DetallePedido", { id: p.pedido_id })}
            >
              Ver detalles del pedido
            </Boton>
          </TarjetaConFecha>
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
