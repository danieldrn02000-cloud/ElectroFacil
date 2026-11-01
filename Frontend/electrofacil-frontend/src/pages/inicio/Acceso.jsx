import Boton from "../../componentes/Boton.jsx";

import { Acceso as Marco } from "../../componentes/componentes.jsx";
export default function Acceso({ navegar, volver }) {
    return (
    <Marco onVolver={volver} imagen={2}>
        <h1>¿TODO LISTO PARA COMENZAR?</h1>
        <div className="menu">
            <Boton className="iniciar-sesion" onClick={() => navegar("IniciarSesion")}> INICIAR SESIÓN</Boton>
            <Boton className="crear-cuenta" onClick={() => navegar("Registro")}>¿No tienes cuenta? ¡Registrate!</Boton>
        </div>
    </Marco>
    );
}
