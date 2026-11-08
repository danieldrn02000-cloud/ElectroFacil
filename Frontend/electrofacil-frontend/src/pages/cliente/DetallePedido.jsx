import Boton from "../../componentes/Boton.jsx";
import HistorialPedido from "../../componentes/HistorialPedido.jsx";
import { Imagen } from "../../componentes/componentes.jsx";

export default function DetallePedido({
  seleccion: p,
  accion,
  navegar,
  personal = false,
}) {
  const todosListos = p.detalles.length > 0 && p.detalles.every((d) => d.listo);
  
  return (
    <section className="detalle-pedido-flujo">
      <h1><strong>Pedido #{p.id}</strong></h1>
      <div className="dos-columnas pedido-resumen-personal">
        <div>
          <p><b>Fecha de recolección programada: </b>{p.programada}</p>
          <p><b>Fecha de creación del pedido: </b> {p.fechaCompleta}</p>
          {p.listo_en && <p><b>Pedido listo en: </b>{p.listo}</p>}
          {p.limite_retiro && (
            <p>
              <b>Limite de retiro: </b>{" "}
              {new Date(p.limite_retiro).toLocaleString("es-MX", {
                timeZone: "America/Mexico_City",
              })}
            </p>
          )}
          {p.limite_prorroga && <p><b>Límite de prórroga: </b> {p.limite}</p>}
          {p.entregado_en && <p><b>Pedido entregado en: </b> {p.entregado}</p>}
          {p.estado === "cancelado" && p.cancelado_en && (
            <p><b>Pedido cancelado en: </b>Pedido cancelado en: {p.entregado}</p>
          )}
        </div>
        <div>
          <p>
            <b>Estado del pedido: </b>{" "}
            <span className={`estado-pedido estado-${p.estado}`}>
              {p.estado}
            </span>
          </p>
          <p>
            <b>Estado del pago </b>{" "}
            <span className={`estado-pedido estado-${p.pago}`}>
              {p.pago === "reembolso pendiente"
                ? "espera de reembolso"
                : p.pago}
            </span>
          </p>
          <p><b>Metodo de pago: </b> {p.metodo === "fisico" ? (<>Mostrador</>) :(<>En linea</>)}</p>
          {personal &&
            (p.estado === "pendiente" ||
              (p.estado === "prorroga" && !p.listo_en)) && (
              <>
                <Boton
                  disabled={!todosListos}
                  onClick={() => accion("pedido-listo", p)}
                >
                  Marcar pedido como listo
                </Boton>
                {!todosListos && (
                  <small>
                    Marca todos los productos como listos para continuar.
                  </small>
                )}
              </>
            )}
          {personal &&
            (p.estado === "listo" ||
              (p.estado === "prorroga" && p.listo_en && todosListos)) && (
              <Boton onClick={() => navegar("FinalizarPedido", p)}>
                Entregar pedido
              </Boton>
            )}
        </div>
      </div>
      <div className="lista">
        {p.detalles.map((d) => (
          <article className="pedido-producto" key={d.id}>
            <Imagen src={d.imagen} />
            <div>
              <p>{d.nombre}</p>
              <p>Cantidad: {d.cantidad}</p>
              <p>Subtotal: ${d.subtotal.toFixed(2)}</p>
            </div>
            {d.listo ? (
              <strong className="producto-listo">Producto listo</strong>
            ) : personal &&
              (p.estado === "pendiente" ||
                (p.estado === "prorroga" && !p.listo_en)) ? (
              <Boton
                onClick={() =>
                  accion("detalle-listo", { pedido: p, detalle: d })
                }
              >
                Marcar como listo
              </Boton>
            ) : (
              <span>
                {p.estado === "cancelado"
                  ? "Producto no preparado"
                  : "Pendiente de preparación"}
              </span>
            )}
          </article>
        ))}
      </div>
      <HistorialPedido eventos={p.historial} />
    </section>
  );
}
