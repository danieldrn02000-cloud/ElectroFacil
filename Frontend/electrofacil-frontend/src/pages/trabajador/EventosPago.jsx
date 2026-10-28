import HistorialPagos from "../../componentes/HistorialPagos.jsx";

// Historial del personal; los eventos se conectarán en una etapa posterior.
export default function EventosPago({ eventosPago = [], ...props }) {
    return <HistorialPagos {...props} pagos={eventosPago} eventos />;
}
