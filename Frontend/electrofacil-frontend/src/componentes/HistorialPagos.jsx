import Boton from "./Boton.jsx";
import { formatearFecha } from "../utils/formatearFecha.js";
import TarjetaConFecha from "./TarjetaConFecha.jsx";
import EncabezadoConAyuda from "./EncabezadoConAyuda.jsx";
import { useState } from 'react';
import { filtrarHistorialPagos, etiquetaMetodoPago, METODOS_PAGO, presentarEstadoPago } from '../utils/historialPagos.js';

// Presentación de pagos y eventos normalizados por el adaptador de lectura.
export default function HistorialPagos({
  pagos = [],
  navegar,
  eventos = false,
}) {
  const [fecha, setFecha] = useState('');
  const [metodo, setMetodo] = useState('');
  const visibles = filtrarHistorialPagos(pagos, fecha, metodo);

  return (
    <section className={`interfaz historial-pagos${eventos ? ' eventos-pago' : ''}`}>
      {eventos && (
        <EncabezadoConAyuda titulo="Eventos de pago" tema="Información sobre pagos">
          <h3>Pagos en línea y en mostrador</h3>
          <p>Este historial incluye los intentos con un estado informado por Mercado Pago y los cobros confirmados en mostrador.</p>
          <h3>Estados del pago</h3>
          <p>Un pago aprobado confirma el cobro. Los pagos pendientes, en proceso o autorizados todavía requieren confirmación. Un pago rechazado o cancelado no completa la compra.</p>
          <p>Usa los filtros de fecha y método para encontrar un pago. Cuando tenga un pedido asociado, puedes abrir sus detalles desde la tarjeta.</p>
        </EncabezadoConAyuda>
      )}
      <div className="historial-pagos-filtros">
        {!eventos && <h1>Mis pagos</h1>}
        
        <label>Fecha<input type="date" value={fecha} onChange={e=>setFecha(e.target.value)} /></label>
        <label>Método de pago<select value={metodo} onChange={e=>setMetodo(e.target.value)}>
          <option value="">Todos los métodos</option>
          {METODOS_PAGO.map(([valor,texto])=><option key={valor} value={valor}>{texto}</option>)}
        </select></label>
        
        {(fecha || metodo) && <Boton type="button" onClick={()=>{setFecha('');setMetodo('');}}>Limpiar filtros</Boton>}
      </div>

      <div
        className="historial-tarjetas"
        tabIndex={0}
        role="region"
        aria-label="Registros consultados"
      >
        {visibles.map((p) => {
          const [estado, tono] = presentarEstadoPago(p.estado);
          return (
            <TarjetaConFecha
              key={p.clave ?? p.id}
              fecha={formatearFecha(p.fecha)}
              fechaIso={p.fecha}
              encabezadoAdicional={eventos && (
                <p className="evento-pago-estado">
                  Estado del pago: <strong data-tono={tono}>{estado}</strong>
                </p>
              )}
            >
              <dl className="datos-ficha datos-dos-columnas">
                <div>
                  <dt>Total</dt>
                  <dd>{p.total == null ? '—' : `$${Number(p.total).toFixed(2)}`}</dd>
                </div>
                <div>
                  <dt>Método de pago</dt>
                  <dd>{etiquetaMetodoPago(p.metodo)}</dd>
                </div>
                {!eventos && (
                  <>
                    <div><dt>Estado del pago</dt><dd>{p.estado ?? '—'}</dd></div>
                    <div><dt>Aprobado el</dt><dd>{formatearFecha(p.aprobado_en)}</dd></div>
                  </>
                )}
                {p.pedido_id && <div><dt>ID del pedido</dt><dd>{p.pedido_id}</dd></div>}
                <div>
                  <dt>{p.origen === 'fisico' ? 'Referencia del cobro' : 'ID del pago'}</dt>
                  <dd>{p.origen === 'fisico' ? `Pedido #${p.pedido_id}` : eventos ? (p.pago_id ?? 'Sin pago registrado aún') : p.id}</dd>
                </div>
                {eventos && p.intento_checkout_id && <div><dt>Intento de pago</dt><dd>{p.intento_checkout_id}</dd></div>}
              </dl>
              {p.pedido_id && (
                <Boton onClick={() => navegar("DetallePedido", { id: p.pedido_id })}>
                  Ver detalles del pedido
                </Boton>
              )}
            </TarjetaConFecha>
          );
        })}

        {!visibles.length && (
          <p className="estado-lista">
            {fecha || metodo ? 'No hay pagos que coincidan con los filtros seleccionados.' : eventos ? "No hay eventos de pago para mostrar." : "No hay pagos para mostrar."}
          </p>
        )}
      </div>
    </section>
  );
}
