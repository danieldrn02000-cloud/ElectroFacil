import Boton from "./Boton.jsx";
import { formatearFecha } from "../utils/formatearFecha.js";
import TarjetaConFecha from "./TarjetaConFecha.jsx";
import { useState } from 'react';
import { filtrarHistorialPagos, etiquetaMetodoPago, METODOS_PAGO } from '../utils/historialPagos.js';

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
    <section className="interfaz historial-pagos">
      <div className="historial-pagos-filtros">
        <h1>{eventos ? "Historial de pagos" : "Mis pagos"}</h1>
        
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
        {visibles.map((p) => (
          <TarjetaConFecha key={p.clave ?? p.id} fecha={formatearFecha(p.fecha)} fechaIso={p.fecha}>
            <dl className="datos-ficha datos-dos-columnas">
              <div>
                <dt>Total</dt>
                <dd>{p.total == null ? '—' : `$${Number(p.total).toFixed(2)}`}</dd>
              </div>
              
              <div>
                <dt>Método de pago</dt>
                <dd>{etiquetaMetodoPago(p.metodo)}</dd>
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
              
              {p.pedido_id ?
              <div>
                <dt>ID del pedido</dt>
                <dd>{p.pedido_id ?? "—"}</dd>
              </div>
              : ""}
              
              <div>
                <dt>{p.origen === 'fisico' ? 'Referencia del cobro' : 'ID del pago'}</dt>
                <dd>{p.origen === 'fisico' ? `Pedido #${p.pedido_id}` : eventos ? (p.pago_id ?? 'Sin pago registrado aún') : p.id}</dd>
              </div>
              {eventos && p.intento_checkout_id && <div><dt>Intento de pago</dt><dd>{p.intento_checkout_id}</dd></div>}
            </dl>
            
            {p.pedido_id ? 
            <Boton
              disabled={p.pedido_id == null}
              onClick={() => navegar("DetallePedido", { id: p.pedido_id })}
            >
              Ver detalles del pedido
            </Boton>
            : ""}
          </TarjetaConFecha> 
        ))}

        {!visibles.length && (
          <p className="estado-lista">
            {fecha || metodo ? 'No hay pagos que coincidan con los filtros seleccionados.' : eventos ? "No hay eventos de pago para mostrar." : "No hay pagos para mostrar."}
          </p>
        )}
      </div>
    </section>
  );
}
