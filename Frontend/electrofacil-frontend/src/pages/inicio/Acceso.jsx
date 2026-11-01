import Boton from "../../componentes/Boton.jsx";

import { Acceso as Marco } from "../../componentes/componentes.jsx";
export default function Acceso({ navegar, volver }) {
    return (
    <Marco onVolver={volver} imagen={2}>
        <h1>¿TODO LISTO PARA COMENZAR?</h1>
        <div className="menu">
            <Boton onClick={() => navegar("IniciarSesion")}>INICIAR SESIÓN</Boton>
            <Boton className="crear-cuenta" onClick={() => navegar("Registro")}>CREAR CUENTA</Boton>
        </div>
    </Marco>
    );
}
