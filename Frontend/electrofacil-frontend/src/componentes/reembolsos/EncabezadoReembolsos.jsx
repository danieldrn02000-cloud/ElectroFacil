import EncabezadoConAyuda from "../EncabezadoConAyuda.jsx";

export default function EncabezadoReembolsos({ personal = false }) {
  return (
    <EncabezadoConAyuda titulo={personal ? 'Reembolsos' : 'Mis reembolsos'}
      tema="Información sobre reembolsos">
      <h3>Cuándo se puede solicitar</h3>
      <p>El cliente puede solicitar un reembolso por un producto defectuoso de un pedido entregado, si la categoría tiene garantía. También puede solicitarlo si ya pagó un pedido que se canceló al vencer el plazo de recolección.</p>
      <h3>Revisión de la solicitud</h3>
      <p>{personal
        ? 'Revisa la solicitud y el artículo cuando corresponda. Si la deniegas, registra el motivo. El sistema notifica la decisión al cliente por correo.'
        : 'Para solicitarlo por un defecto, lleva el artículo con su empaque original a la tienda. El personal revisará la solicitud y recibirás su decisión por correo. Puedes cancelarla mientras esté pendiente.'}</p>
      <h3>Devolución en mostrador</h3>
      <p>{personal
        ? 'La devolución se entrega en efectivo, incluso si el pago fue en línea. Para finalizarla, usa el código de seis dígitos que te presente el cliente.'
        : 'Si aprueban la solicitud, lleva el código de seis dígitos de los detalles del reembolso. La devolución se entrega en efectivo en mostrador, incluso si pagaste en línea.'}</p>
    </EncabezadoConAyuda>
  );
}
