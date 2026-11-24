import { compararPedidos } from "../../utils/ordenPedidos.js";
import { formatearFechaPedido } from "../../utils/fechaPedido.js";
import { useState } from "react";
import Boton from "../../componentes/Boton.jsx";

// Agenda por fecha programada; las ventas sin programación usan su fecha de creación.
export default function Pedidos({ pedidos, navegar, cliente = false }) {
  const [fecha, setFecha] = useState("");
  const [estado, setEstado] = useState("");
  const [franja, setFranja] = useState("");
  const franjas = [
    ...new Set(
      pedidos
        .filter((p) => !fecha || p.programacion.fecha === fecha)
        .map((p) => p.programacion.hora)
        .filter(Boolean),
    ),
  ].sort();
  const items = pedidos
    .filter(
      (p) =>
        (!fecha || p.programacion.fecha === fecha) &&
        (!estado ||
          (estado === "reembolso pendiente"
            ? p.pago === estado
            : p.estado === estado)) &&
        (!franja || p.programacion.hora === franja),
        
    )
    .sort((a, b) => compararPedidos(a, b, !cliente));
  return (
    <section className="pedidos-pagina">
      <header className="pedidos-filtros">
        <h1>{cliente ? "MIS PEDIDOS" : "PEDIDOS"}</h1>
        <label>
          Fecha
          <input
            aria-label="Fecha"
            type="date"
            value={fecha}
            onChange={(e) => {
              setFecha(e.target.value);
              setFranja("");
            }}
          />
        </label>
        <label>
          Franja
          <select
            aria-label="Franja"
            value={franja}
            onChange={(e) => setFranja(e.target.value)}
          >
            <option value="">Todas</option>
            {franjas.map((h) => (
              <option key={h}>{h}</option>
            ))}
          </select>
        </label>
        <label>
          Estado
          <select
            aria-label="Estado"
            className={`estado-pedido estado-${estado}`}
            value={estado}
            onChange={(e) => setEstado(e.target.value)}
          >
            <option value="">Todos</option>
            {[
              "pendiente",
              "listo",
              "finalizado",
              "cancelado",
              "prorroga",
              "reembolso pendiente",
              ...(!cliente ? ["mostrador"] : []),
            ].map((e) => (
              <option className={`estado-pedido estado-${e}`} key={e} value={e}>
                {e === "reembolso pendiente"
                  ? "ESPERA DE REEMBOLSO"
                  : e.toUpperCase()}
              </option>
            ))}
          </select>
        </label>
      </header>

      {!cliente && <p className="pedido-criterio-orden">Pendientes primero, de la fecha programada más antigua a la más reciente; después, los demás pedidos del más reciente al más antiguo.</p>}
      <div className="lista" role="region" aria-label="Pedidos">
        {items.map((p) => (
          <article key={p.id} className="pedido-listado">
            <h2>
              <span className={`estado-pedido estado-${p.estado}`}>
                {p.pago === "reembolso pendiente"
                  ? "ESPERA DE REEMBOLSO"
                  : p.estado.toUpperCase()}
              </span>{" "}
              <span className="pedido-programada">{p.programada}</span>
              {p.cancelado_en ? <span className="pedido-fecha-cierre">Cancelado el: {formatearFechaPedido(p.cancelado_en)}</span>
                : p.entregado_en && <span className="pedido-fecha-cierre">Finalizado el: {formatearFechaPedido(p.entregado_en)}</span>}

            </h2>
            <div className="pedido-tarjeta">
              <div>
                <p><b>ID: </b>{p.id}</p>
                <p><b>Usuario: </b>{p.registro_usuario}</p>
                <p><b>Fecha de creación del pedido: </b> {p.fechaCompleta}</p>
              </div>
              <Boton onClick={() => navegar("DetallePedido", p)}>
                Detalles del pedido
              </Boton>
            </div>
          </article>
        ))}
        {!items.length && <p>No hay pedidos con estos filtros.</p>}
      </div>
    </section>
  );
}
