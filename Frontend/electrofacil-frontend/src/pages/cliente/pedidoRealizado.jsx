import { useState } from "react";
import Boton from "../../componentes/Boton.jsx";
import QrPantallaCompleta from "../../componentes/pedidos/QrPantallaCompleta.jsx";
import { useRecoleccionPedido } from "../../hooks/useRecoleccionPedido.js";

// Instrucciones de recolección con los plazos y operaciones disponibles en el sistema.
export default function PedidoRealizado({ seleccion: pedido, navegar }) {
  const [mostrarQr, setMostrarQr] = useState(false);
  const { recoleccion, errorRecoleccion, cargandoRecoleccion } =
    useRecoleccionPedido(pedido);

  return (
    <section className="pedido-realizado">
      <h1>¡Felicitaciones, tu pedido fue realizado con éxito!</h1>
      <div className="pedido-realizado-texto">
        <h2>DETALLES DE RECOLECCIÓN:</h2>
        <ul>
          <li>
            Tu método de pago es: <strong>{pedido.metodo === "virtual" ? "Pago en línea con Mercado Pago" : "Pago en mostrador"}</strong>.
          </li>
          <li>
            Fecha de recolección programada:{" "}
            <strong>{pedido.programada}</strong>.
          </li>
          <li>
            Muestra tu <strong>código QR</strong> cuando tu pedido esté listo
            para que podamos entregarte tus productos.
          </li>
          <li>Recibirás un aviso en el sitio cuando tu pedido esté listo.</li>
          <li>
            Tendrás 24 horas de retiro y otras 24 horas de prórroga, contadas
            desde la programación o la preparación, lo que ocurra después.
          </li>
          <li>
            Si el QR no funciona, proporciona el{" "}
            <strong>código de recolección de seis dígitos</strong> que aparece
            en los detalles de tu pedido.
          </li>
          <li>
            Como última alternativa, podrás ingresar tu contraseña ante el
            personal para identificarte.
          </li>
        </ul>
      </div>
      {cargandoRecoleccion && (
        <p role="status">Cargando código de recolección…</p>
      )}
      {errorRecoleccion && (
        <p role="alert" className="error-formulario">
          {errorRecoleccion}
        </p>
      )}

      <div className="pedido-realizado-acciones">
        <Boton onClick={() => navegar("DetallePedido", pedido)}>
          Detalles de tu pedido
        </Boton>
        <Boton disabled={!recoleccion} onClick={() => setMostrarQr(true)}>
          Ver QR
        </Boton>
        <Boton onClick={() => navegar("Principal")}>
          Volver a la página principal
        </Boton>
      
      </div>
      {mostrarQr && recoleccion && (
        <QrPantallaCompleta
          qr={recoleccion.qr}
          pedidoId={pedido.id}
          cerrar={() => setMostrarQr(false)}
        />
      )}
    </section>
  );
}
