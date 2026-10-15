
import { Acceso as Marco } from "../../componentes/componentes.jsx";
export default function Acceso({ navegar }) {
    return (
    <Marco>
        <div className="menu">
            <button onClick={() => navegar("IniciarSesion")}>INICIAR SESIÓN</button>
            <button onClick={() => navegar("Registro")}>CREAR UNA CUENTA</button>
        </div>
    </Marco>
    );
}
