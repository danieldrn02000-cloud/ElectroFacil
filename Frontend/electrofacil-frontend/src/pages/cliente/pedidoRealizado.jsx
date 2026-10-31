import Boton from "../../componentes/Boton.jsx";
import React from "react";

export default function PedidoRealizado({
  seleccion: pedido,
  navegar,
  accion,
}) {
  return (
    <section className="pedido-realizado">
      <h1>¡Felicitaciones tu pedido fue realizado con éxito!</h1>
      <ul>
        <li>
          No olvides mostrar tu código QR para poder entregarte tus productos
        </li>
        <li>Te enviaremos un correo cuando tu pedido esté listo</li>
        <li>
          Recuerda que tienes hasta dos días hábiles después de que tu pedido
          esté listo para pasar por él.
        </li>
      </ul>
      <div className="pedido-realizado-acciones">
        <Boton onClick={() => navegar("DetallePedido", pedido)}>
          Detalles de tu pedido
        </Boton>
        <Boton onClick={() => accion("ver-qr", pedido)}>Ver QR</Boton>
        <Boton onClick={() => navegar("Principal")}>
          Volver a la página principal
        </Boton>
      </div>
    </section>
  );
}
