import { Acceso, Campo } from "../../componentes/componentes.jsx";
export default function IniciarSesion({ navegar, accion }) {
    return (
        <Acceso>
            <form
                className="formulario"
                onSubmit={(e) => {
                e.preventDefault();
                    accion(
                        "iniciar-sesion",
                        Object.fromEntries(new FormData(e.currentTarget)),
                    );
                }}
            >
                <Campo
                    name="registro"
                    placeholder="Registro"
                    required
                    autoComplete="username"
                />
                <Campo
                    name="password"
                    placeholder="Contraseña"
                    type="password"
                    required
                    autoComplete="current-password"
                />
                <button>INICIAR SESIÓN</button>
            </form>
        <button className="enlace" onClick={() => navegar("Registro")}>
            ¿Aún no crear tu cuenta? ¡Registrate!
        </button>
    </Acceso>
    );
}
