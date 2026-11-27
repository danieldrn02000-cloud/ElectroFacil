import ListaReembolsos from '../../componentes/reembolsos/ListaReembolsos.jsx';
import EncabezadoReembolsos from '../../componentes/reembolsos/EncabezadoReembolsos.jsx';

// Las solicitudes llegan del servidor ordenadas de más reciente a más antigua.
// La lista compartida conserva el orden y la navegación del cliente.
export default function MisReembolsos(props) {
  return (
    <section>
      <EncabezadoReembolsos />
      <ListaReembolsos {...props} />
    </section>
  );
}
