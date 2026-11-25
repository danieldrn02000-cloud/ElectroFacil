import RevisionReembolso from "../../componentes/reembolsos/RevisionReembolso.jsx";
import Boton from "../../componentes/Boton.jsx";
import { Imagen } from "../../componentes/componentes.jsx";
import { etiquetaReembolso } from "../../utils/estadosReembolso.js";

// La decisión y la devolución efectiva son datos distintos; no inventar fecha de reembolso.
export default function DetalleReembolso({
  seleccion: r,
  navegar,
  accion,
  personal = false,
}) {
  return (
    <section className="detalle-reembolso">
      <h1>Reembolso #{r.id}</h1>
      <div className="resumen-operacion">
        <div>
          <p>
            <b>Fecha de solicitud: </b>
            {r.fechaCompleta}
          </p>
          <p>
            <b>ID del pedido: </b>
            {r.pedido_id ?? "—"}
          </p>
          {r.reembolsado_en && <p>Reembolsado en: {r.reembolsado}</p>}
          <p>
            <b>Motivo: </b>
            {r.motivo}
          </p>
          <RevisionReembolso solicitud={r} />
          {r.estado === "denegado" && r.observacion_revision && (
            <p>
              <b>Motivo del rechazo: </b>
              {r.observacion_revision}
            </p>
          )}
          {r.estado === "aprobado" &&
            r.metodo_devolucion === "efectivo" &&
            !r.finalizado && (
              <p>
                <b>
                  Pasa a mostrador y muestra tu código de reembolso para recibir
                  el dinero en efectivo.
                </b>
              </p>
            )}
        </div>

        <div>
          <div className="acciones">
            <Boton
              className="reembolso-amarillo"
              disabled={!r.pedido_id}
              onClick={() => navegar("DetallePedido", { id: r.pedido_id })}
            >
              Ver pedido
            </Boton>
            {!personal && (
              <Boton
                className="reembolso-cancelar"
                disabled={r.estado !== "pendiente"}
                onClick={() => accion("cancelar-reembolso-cliente", r)}
              >
                Cancelar reembolso
              </Boton>
            )}
          </div>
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
              <strong>
                Devolución {r.finalizado ? "FINALIZADA" : "PENDIENTE"}
              </strong>
            </p>
          )}
          
          <p>
            <b>Método de reembolso: </b>
            {r.metodo_devolucion === "en_linea" ? "En línea" : "En efectivo"}
          </p>
        </div>
      </div>

      {r.detalles.map((d) => (
        <article className="reembolso-producto-cliente" key={d.id}>
          <Imagen src={d.imagen} texto={d.nombre} />
          <div>
            <strong>{d.nombre}</strong>
            <p>Cantidad: {d.cantidad}</p>
            <b>Subtotal: ${d.subtotal.toFixed(2)}</b>
          </div>
          <Boton
            className="reembolso-amarillo"
            onClick={() => navegar("Producto", { id: d.producto_id })}
          >
            Ver producto
          </Boton>
        </article>
      ))}
    </section>
  );
}
