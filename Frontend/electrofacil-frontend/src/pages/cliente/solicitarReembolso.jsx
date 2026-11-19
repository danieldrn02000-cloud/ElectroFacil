import { useState } from "react";
import Boton from "../../componentes/Boton.jsx";
import { Imagen } from "../../componentes/componentes.jsx";
import ConfirmarSolicitud from "../../componentes/reembolsos/ConfirmarSolicitud.jsx";
import { puedeSolicitarReembolso, canceladoPagadoPorProrroga } from '../../utils/reembolsosPedido.js';

// Una sola línea histórica; la elegibilidad se verifica nuevamente en el servidor.
export default function SolicitarReembolso({
  seleccion: pedido,
  navegar,
  accion,
}) {
  const [seleccion, setSeleccion] = useState(null);
  const [confirmar, setConfirmar] = useState(false);
  const vencido = canceladoPagadoPorProrroga(pedido);
  const detalles = puedeSolicitarReembolso(pedido)
    ? pedido.detalles.filter((d) => vencido || !d.sin_garantia)
    : [];
  const detalle = detalles.find((d) => d.id === seleccion);

  return (
    <section className="solicitar-reembolso">
      <h1>Crear solicitud de reembolso</h1>
      {vencido ? <p>Tu pedido pagado fue cancelado porque venció la prórroga de recolección. Puedes solicitar la devolución en efectivo de los productos que no recibiste.</p> : <p>
        Si consideras que algún producto de tu pedido está defectuoso puedes
        iniciar una solicitud de reembolso, que será atendida por el personal de
        la tienda.{" "}
        <a
          href="/CategoriasSinGarantia"
          onClick={(e) => {
            e.preventDefault();
            navegar("CategoriasSinGarantia");
          }}
        >
          Consulta la lista de categorías sin garantía
        </a>
        .
      </p>}
      
      <p>
        <strong>Elige el producto para solicitar el reembolso.</strong> Solo
        puedes elegir un producto por solicitud
      </p>
      {detalles.map((d) => (
        <article className="reembolso-producto-cliente" key={d.id}>
          <Imagen src={d.imagen} texto={d.nombre} />
          <div>
            <strong>{d.nombre}</strong>
            <p>Cantidad: {d.cantidad}</p>
            <b>Subtotal: ${d.subtotal.toFixed(2)}</b>
          </div>
          <Boton
            className="reembolso-amarillo"
            aria-pressed={seleccion === d.id}
            onClick={() => setSeleccion(d.id)}
          >
            {seleccion === d.id ? "Añadido" : "Añadir a la solicitud"}
          </Boton>
        </article>
      ))}
      {!detalles.length && (
        <p>No hay productos con garantía disponibles para esta solicitud.</p>
      )}
      
      <Boton
        className="reembolso-amarillo reembolso-iniciar"
        disabled={!detalle}
        onClick={() => setConfirmar(true)}
      >
        Iniciar solicitud de reembolso
      </Boton>
      
      <Boton onClick={() => navegar("DetallePedido", pedido)}>
        Volver al pedido
      </Boton>
      
      {confirmar && detalle && (
        <ConfirmarSolicitud
          detalle={detalle}
          pedido={pedido}
          accion={accion}
          cerrar={() => setConfirmar(false)}
        />
      )}
    </section>
  );
}
