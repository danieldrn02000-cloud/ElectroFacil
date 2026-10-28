import PanelOperaciones from "../../componentes/PanelOperaciones.jsx";

// Panel de accesos del rol; no ejecuta operaciones de negocio.
export default function Panel(props) {
    return <PanelOperaciones {...props} administrador />;
}
