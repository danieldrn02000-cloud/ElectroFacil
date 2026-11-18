import { useState } from "react";
import Boton from "../../componentes/Boton.jsx";
import { Imagen } from "../../componentes/componentes.jsx";
import { etiquetaReembolso } from "../../utils/estadosReembolso.js";
import { formatearFecha } from "../../utils/formatearFecha.js";
import DecisionSolicitud from "../../componentes/reembolsos/DecisionSolicitud.jsx";
import FinalizarReembolso from '../../componentes/reembolsos/FinalizarReembolso.jsx';

// El personal puede resolver solo una solicitud pendiente; los demás estados son de consulta.
export default function DetalleReembolso({ seleccion: r, navegar, accion }) {
  const [decision, setDecision] = useState(null);
  
  return (
    <section className="detalle-reembolso detalle-reembolso-personal">
      <div className="encabezado">
        <h1>Reembolso #{r.id}</h1>
        <Boton onClick={() => navegar("Reembolsos")}>Volver</Boton>
      </div>

      <div className="resumen-operacion">
        <div>
          <p>
            <b>Fecha de solicitud: </b>
            {r.fechaCompleta}
          </p>
          <p>
            <b>Usuario: </b>
            {r.registro_usuario ?? "—"}
          </p>
          <p>
            <b>Motivo: </b>
            {r.motivo}
          </p>
          {r.revisado_en && (
            <p>
              <b>Revisado en: </b>
              {formatearFecha(r.revisado_en)}
            </p>
          )}
          {r.observacion_revision && (
            <p>
              {r.estado === "denegado"
                ? "Motivo del rechazo"
                : "Observación de la revisión"}
              : {r.observacion_revision}
            </p>
          )}
          {r.reembolsado_en && (
            <p>
              <b>Reembolsado en: </b>
              {r.reembolsado}
            </p>
          )}
        </div>
        <div>
          {r.estado === "aprobado" &&
            r.metodo_devolucion === "efectivo" &&
            !r.finalizado && (
              <FinalizarReembolso solicitud={r} accion={accion} />
            )}
          <p>
            <b>Producto: </b>
            {r.detalles[0]?.nombre ??
              "Solicitud histórica sin línea individual"}
          </p>
          <p>
            <b>Estado del reembolso: </b>
            <strong className={`reembolso-estado reembolso-${r.estado}`}>
              {etiquetaReembolso(r.estado)}
            </strong>
          </p>
          <p>
            <b>Total a reembolsar: </b>${r.total.toFixed(2)}
          </p>
          {r.codigo && (
            <p>
              <b>Código de reembolso: </b>
              <output className="codigo-reembolso">
                {r.codigo.slice(0, 3)} {r.codigo.slice(3)}
              </output>
            </p>
          )}
          {r.estado === "aprobado" && (
            <p>
              <b>Devolución{" "}
              {r.finalizado ? "FINALIZADA" : "PENDIENTE"}
            </b></p>
          )}
          <p>
            <b>Medio de devolución: </b>
            {r.metodo_devolucion === "en_linea" ? "En línea" : "En efectivo"}
          </p>
          {r.estado === "aprobado" &&
            r.metodo_devolucion === "en_linea" &&
            !r.finalizado && (
              <p>
                Devolución en línea pendiente de implementación. Todavía no se
                ha devuelto dinero.
              </p>
            )}
        </div>
      </div>

      <div className="reembolso-decisiones">
        {r.estado === "pendiente" && (
          <Boton onClick={() => setDecision("aprobado")}>
            Aceptar solicitud
          </Boton>
        )}
        <Boton
          className="reembolso-amarillo"
          disabled={!r.pedido_id}
          onClick={() => navegar("DetallePedido", { id: r.pedido_id })}
        >
          Detalles del pedido
        </Boton>
        {r.estado === "pendiente" && (
          <Boton
            className="reembolso-cancelar"
            onClick={() => setDecision("denegado")}
          >
            Denegar solicitud
          </Boton>
        )}
      </div>
      {r.detalles.map((d) => (
        <article className="reembolso-producto-cliente" key={d.id}>
          <Imagen src={d.imagen} texto={d.nombre} />
          <div>
            <strong>{d.nombre}</strong>
            <p>Cantidad: {d.cantidad}</p>
            <b>Subtotal: ${d.subtotal.toFixed(2)}</b>
          </div>
        </article>
      ))}
      {decision && (
        <DecisionSolicitud
          solicitud={r}
          decision={decision}
          accion={accion}
          cerrar={() => setDecision(null)}
        />
      )}
    </section>
  );
}
