import DetallePedido from "../cliente/DetallePedido.jsx";
// La entrega comparte las mismas validaciones y confirmación del detalle.
export default function FinalizarPedido(props) { return <DetallePedido {...props} personal />; }
