import Boton from "../../componentes/Boton.jsx";

// Confirmación con los plazos reales; QR y avisos por correo aún no están configurados.
export default function PedidoRealizado({ seleccion: pedido, navegar }) {
  return <section className="pedido-realizado">
    <h1>¡Felicitaciones, tu pedido fue realizado con éxito!</h1>
    <div className="pedido-realizado-texto">
      <p>Tu pedido #{pedido.id} quedó registrado. Pagarás al recoger tus productos en tienda.</p>
      <p>Fecha de recolección programada: <strong>{pedido.programada}</strong>.</p>
      <p>Consulta en Mis pedidos cuándo esté listo y sus límites de retiro y prórroga.</p>
      <p>El código QR y la identificación para la entrega estarán disponibles próximamente.</p>
    </div>
    <div className="pedido-realizado-acciones">
      <Boton onClick={() => navegar("DetallePedido", pedido)}>Detalles de tu pedido</Boton>
      <Boton disabled title="El código QR aún no está configurado">Ver QR</Boton>
      <Boton onClick={() => navegar("Principal")}>Volver a la página principal</Boton>
    </div>
  </section>;
}
