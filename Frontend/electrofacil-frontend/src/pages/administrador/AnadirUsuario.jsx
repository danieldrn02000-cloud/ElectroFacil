import Boton from "../../componentes/Boton.jsx";
import { useState } from "react";
import { Campo } from "../../componentes/componentes.jsx";

// Formulario de presentación: no registra usuarios ni reutiliza el alta de clientes.
export default function AnadirUsuario({ accion, navegar }) {
    const [password, setPassword] = useState("");
    const [confirmacion, setConfirmacion] = useState("");
    const [error, setError] = useState("");
    return <section className="interfaz">
        <div className="encabezado"><h1>Añadir nuevo usuario</h1><Boton onClick={() => navegar("Usuarios")}>Cancelar</Boton></div>
        <form className="alta-usuario" onSubmit={(e) => {
            e.preventDefault();
            if (password !== confirmacion) { setError("Las contraseñas no coinciden."); return; }
            setError("");
            accion("guardar-usuario");
        }}>
            <div className="formulario">
                <Campo titulo="Registro" name="registro" inputMode="numeric" pattern="[0-9]+" required />
                <Campo titulo="Nombre" name="nombre" autoComplete="given-name" required />
                <Campo titulo="Apellido(s)" name="apellidos" autoComplete="family-name" required />
                <Campo titulo="Correo institucional" name="correo" type="email" autoComplete="email" required />
                <Campo titulo="Contraseña" type="password" autoComplete="new-password" required value={password} onChange={(e) => setPassword(e.target.value)} />
                <Campo titulo="Confirmar contraseña" type="password" autoComplete="new-password" required value={confirmacion} onChange={(e) => setConfirmacion(e.target.value)} />
                {error && <p role="alert" className="error-formulario">{error}</p>}
            </div>
            <div className="alta-usuario-acciones">
                <label className="campo"><span>Rol</span><select name="rol" defaultValue="cliente">
                    <option value="cliente">Cliente</option><option value="trabajador">Trabajador</option><option value="administrador">Administrador</option>
                </select></label>
                <Boton type="submit">Añadir usuario</Boton>
            </div>
        </form>
    </section>;
}
