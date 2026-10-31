import Boton from "./Boton.jsx";
import { iconoPanel } from "../app/recursosVisuales.js";

// Accesos distribuidos en filas de dos, sin alturas ligadas a la ventana.
export default function PanelOperaciones({ navegar, administrador = false }) {
    const items = [
        ["Pedidos", "Pedidos"], ["Inventario", "Inventario"],
        ["Reembolsos", "Reembolsos"],
        administrador ? ["Administrar usuarios", "Usuarios"] : ["Historial de notificaciones", "Notificaciones"],
        ["Pagos", "EventosPago"],
        administrador ? ["Historial de notificaciones", "Notificaciones"] : ["Ver categorías", "Principal"],
    ];
    if (administrador) items.push(["Ver categorías", "Principal"], ["Ver historial de sugerencias", "Sugerencias"]);
    return <section className="interfaz panel-operaciones">
        <h1>Panel del {administrador ? "administrador" : "trabajador"}</h1>
        <nav className="panel-cuadricula" aria-label="Operaciones">
            {items.map(([titulo, pagina]) => <Boton key={pagina} onClick={() => navegar(pagina)}>
                <span className="panel-icono-marco">{iconoPanel(pagina) ? <img className="icono-panel" src={iconoPanel(pagina)} alt="" /> : <span className="icono-panel icono-vacio" aria-hidden="true" />}</span>
                <span className="panel-etiqueta">{titulo}</span>
            </Boton>)}
        </nav>
    </section>;
}
