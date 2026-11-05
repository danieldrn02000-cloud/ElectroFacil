import { useState } from "react";
import Boton from "../../componentes/Boton.jsx";
import HistorialPedido from "../../componentes/HistorialPedido.jsx";
import { Imagen } from "../../componentes/componentes.jsx";
import ConfirmarEntrega from "../../componentes/ConfirmarEntrega.jsx";

export default function DetallePedido({ seleccion: p, accion, personal = false }) {
  const [entregar, setEntregar] = useState(false);
  const [metodo, setMetodo] = useState("efectivo");
  const todosListos = p.detalles.length > 0 && p.detalles.every((d) => d.listo);
  return <section className="detalle-pedido-flujo">
    <h1>Pedido #{p.id}</h1><div className="dos-columnas pedido-resumen-personal">
      <div><p>Fecha de recolección programada: {p.programada}</p><p>Fecha de creación del pedido: {p.fechaCompleta}</p>
        {p.listo_en && <p>Pedido listo en: {p.listo}</p>}
        {p.limite_retiro && <p>Límite de retiro: {new Date(p.limite_retiro).toLocaleString("es-MX", { timeZone: "America/Mexico_City" })}</p>}
        {p.limite_prorroga && <p>Límite de prórroga: {p.limite}</p>}
        {p.entregado_en && <p>Pedido entregado en: {p.entregado}</p>}
        {p.estado === "cancelado" && p.cancelado_en && <p>Pedido cancelado en: {p.entregado}</p>}
      </div>
      <div><p>Estado del pedido: <span className={`estado-pedido estado-${p.estado}`}>{p.estado}</span></p><p>Estado del pago: <span className={`estado-pedido estado-${p.pago}`}>{p.pago}</span></p><p>Método de pago: {p.metodo}</p>
        {personal && p.estado === "pendiente" && <><Boton disabled={!todosListos} onClick={() => accion("pedido-listo", p)}>Marcar pedido como listo</Boton>{!todosListos && <small>Marca todos los productos como listos para continuar.</small>}</>}
        {personal && p.estado === "listo" && <Boton onClick={() => setEntregar(true)}>Entregar pedido</Boton>}
      </div>
    </div>
    <div className="lista">{p.detalles.map((d) => <article className="pedido-producto" key={d.id}>
      <Imagen src={d.imagen} /><div><p>{d.nombre}</p><p>Cantidad: {d.cantidad}</p><p>Subtotal: ${d.subtotal.toFixed(2)}</p></div>
      {d.listo ? <strong className="producto-listo">Producto listo</strong> : personal && p.estado === "pendiente" ? <Boton onClick={() => accion("detalle-listo", { pedido: p, detalle: d })}>Marcar como listo</Boton> : <span>Pendiente de preparación</span>}
    </article>)}</div>
    <HistorialPedido eventos={p.historial} />
    {entregar && <ConfirmarEntrega total={p.total} cerrar={() => setEntregar(false)} confirmar={() => accion("entregar-pedido", { pedido: p, metodo })}>
      <fieldset><legend>Pago físico recibido</legend>{["efectivo", "tarjeta"].map((m) => <label key={m}><input type="radio" name="pago-entrega" value={m} checked={metodo === m} onChange={() => setMetodo(m)} />{m}</label>)}</fieldset>
    </ConfirmarEntrega>}
  </section>;
}
