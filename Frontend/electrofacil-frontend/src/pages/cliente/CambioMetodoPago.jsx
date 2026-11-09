import Boton from "../../componentes/Boton.jsx";

// Interfaz informativa: no envía solicitudes ni simula un cambio de pago.
export default function CambioMetodoPago({ seleccion: pedido, navegar }) {
  const enLinea = pedido.metodo === "virtual";
  return <section className="cambio-pago-pagina">
    <h1>Cambiar método de pago</h1>
    <p>Si deseas pagar de otra manera puedes cambiar tu método de pago.</p>
    <p>Tu método de pago actual es: <strong>{enLinea ? "En línea" : "Pago en mostrador"}</strong>.</p>
    <p>Recuerda que al pagar en línea tienes que pagar antes de recibir tu pedido.</p>
    <Boton className="cambio-pago-pendiente" disabled>Cambiar a {enLinea ? "pago en mostrador" : "pago en línea"}</Boton>
    <p>El cambio de método de pago estará disponible próximamente.</p>
    <Boton onClick={() => navegar("DetallePedido", pedido)}>Volver a detalles</Boton>
  </section>;
}
