import Pedidos from "../trabajador/Pedidos.jsx";
// La API limita la colección a la cuenta autenticada.
export default function MisPedidos(props) { return <Pedidos {...props} cliente />; }
