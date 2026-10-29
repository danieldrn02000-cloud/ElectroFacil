import HistorialPagos from "../../componentes/HistorialPagos.jsx";

// Historial de eventos reales consultados para el personal.
export default function EventosPago({ eventosPago = [], ...props }) {
    return <HistorialPagos {...props} pagos={eventosPago} eventos />;
}
