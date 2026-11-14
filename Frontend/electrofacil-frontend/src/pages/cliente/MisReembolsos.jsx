import ListaReembolsos from '../../componentes/reembolsos/ListaReembolsos.jsx';

// Las solicitudes llegan del servidor ordenadas de más reciente a más antigua.
// La lista compartida conserva el orden y la navegación del cliente.
export default function MisReembolsos(props) {
  return <section><h1>Mis reembolsos</h1><ListaReembolsos {...props} /></section>;
}
