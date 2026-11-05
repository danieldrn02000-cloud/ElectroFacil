import { useState } from "react";
import Boton from "../../componentes/Boton.jsx";
import { Campo } from "../../componentes/componentes.jsx";
import EstadoNotificacion from "../../componentes/notificaciones/EstadoNotificacion.jsx";
import { formatearFecha } from "../../utils/formatearFecha.js";
import { fechaFiltro } from "../../adaptadores/datosInterfaz.js";

// El historial filtra la colección completa por último intento y estado, sin ocultar fallos de carga.
export default function Notificaciones({ notificaciones = [], navegar }) {
  const [fecha, setFecha] = useState("");
  const [estado, setEstado] = useState("");
  const visibles = notificaciones
    .filter(
      (n) =>
        (!fecha || fechaFiltro(n.ultimo_intento_en) === fecha) &&
        (!estado || n.estado === estado),
    )
    .sort(
      (a, b) =>
        new Date(b.ultimo_intento_en || b.creado_en) -
        new Date(a.ultimo_intento_en || a.creado_en),
    );
  return (
    <section className="interfaz notificaciones-pagina">
      <h1>HISTORIAL DE NOTIFICACIONES</h1>
      <div className="notificaciones-filtros">
        <Campo
          titulo="Fecha de último intento"
          type="date"
          value={fecha}
          onChange={(evento) => setFecha(evento.target.value)}
        />
        <label className="campo">
          <span>Estado</span>
          <select
            aria-label="Estado"
            value={estado}
            onChange={(evento) => setEstado(evento.target.value)}
          >
            <option value="">Todos</option>
            <option value="pendiente">Pendiente</option>
            <option value="fallido">Fallido</option>
            <option value="enviado">Enviado</option>
          </select>
        </label>
      </div>
      <div
        className="notificaciones-lista"
        role="region"
        aria-label="Historial de notificaciones"
      >
        {visibles.map((n) => (
          <article className="notificacion-registro" key={n.id}>
            <h2>
              Destinatario: <span>{n.destinatario}</span>
            </h2>
            <div className="tarjeta-registro notificacion-tarjeta">
              <div>
                <p>
                  <strong>Último intento en:</strong>{" "}
                  <time dateTime={n.ultimo_intento_en || undefined}>
                    {formatearFecha(n.ultimo_intento_en)}
                  </time>
                </p>
                <p>
                  Estado: <EstadoNotificacion estado={n.estado} />
                </p>
                <p>Tipo: {n.tipo}</p>
              </div>
              <Boton
                className="notificacion-accion"
                onClick={() => navegar("DetalleNotificacion", n)}
              >
                Ver detalles
              </Boton>
            </div>
          </article>
        ))}
        {!visibles.length && (
          <p className="estado-lista">
            No hay notificaciones que coincidan con los filtros.
          </p>
        )}
      </div>
    </section>
  );
}
