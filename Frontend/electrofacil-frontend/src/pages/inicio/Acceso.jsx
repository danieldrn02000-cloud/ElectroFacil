
import { Acceso as Marco } from "../../componentes/componentes.jsx";
export default function Acceso({ navegar, volver }) {
    return (
    <Marco onVolver={volver}>
        <div className="menu">
            <button onClick={() => navegar("IniciarSesion")}>INICIAR SESIÓN</button>
            <button onClick={() => navegar("Registro")}>CREAR UNA CUENTA</button>
        </div>
    </Marco>
    );
}
