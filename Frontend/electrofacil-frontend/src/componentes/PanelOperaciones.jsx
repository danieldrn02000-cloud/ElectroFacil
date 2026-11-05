import Boton from "./Boton.jsx";
import { iconoPanel } from "../app/recursosVisuales.js";

// Pedidos e inventario a todo el ancho; el resto conserva dos columnas simétricas.
export default function PanelOperaciones({ navegar, administrador = false, nuevosPedidos = false }) {
    const items = [
        ["Pedidos", "Pedidos"], ["Inventario", "Inventario"],
        ["Reembolsos", "Reembolsos"],
        ...(administrador ? [["Administrar usuarios", "Usuarios"]] : []),
        ["Pagos", "EventosPago"], ["Historial de notificaciones", "Notificaciones"],
        ["Ver categorías", "Principal"],
        ...(administrador ? [["Ver historial de sugerencias", "Sugerencias"]] : []),
    ];
    return <section className="interfaz panel-operaciones">
        <h1>Panel del {administrador ? "administrador" : "trabajador"}</h1>
        <nav className="panel-cuadricula" aria-label="Operaciones">
            {items.map(([titulo, pagina]) => <Boton key={pagina} onClick={() => navegar(pagina)}>
                <span className="panel-icono-marco">{iconoPanel(pagina) ? <img className="icono-panel" src={iconoPanel(pagina)} alt="" /> : <span className="icono-panel icono-vacio" aria-hidden="true" />}</span>
                <span className={`panel-etiqueta ${pagina === "Pedidos" && nuevosPedidos ? "pedidos-nuevos" : ""}`}>{titulo}</span>
            </Boton>)}
        </nav>
    </section>;
}
