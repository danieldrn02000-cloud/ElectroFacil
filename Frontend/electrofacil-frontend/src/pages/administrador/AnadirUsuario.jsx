import Boton from "../../componentes/Boton.jsx";
import { Campo } from "../../componentes/componentes.jsx";
import { useAltaUsuario } from "../../hooks/useAltaUsuario.js";

// Formulario administrativo: el rol viaja al backend y el código se envía al administrador.
export default function AnadirUsuario({ accion, navegar }) {
  const { error, enviando, enviar } = useAltaUsuario(accion);
  return (
    <section className="interfaz">
      <div className="encabezado">
        <h1>Añadir nuevo usuario</h1>
        <Boton disabled={enviando} onClick={() => navegar("Usuarios")}>
          Cancelar
        </Boton>
      </div>
      <form className="alta-usuario" onSubmit={enviar} aria-busy={enviando}>
        <div className="formulario">
          <Campo
            titulo="Registro"
            name="registro"
            inputMode="numeric"
            pattern="[0-9]+"
            required
            disabled={enviando}
          />
          <Campo
            titulo="Nombre"
            name="nombre"
            autoComplete="given-name"
            maxLength={100}
            required
            disabled={enviando}
          />
          <Campo
            titulo="Apellido(s)"
            name="apellidos"
            autoComplete="family-name"
            maxLength={100}
            required
            disabled={enviando}
          />
          <Campo
            titulo="Correo institucional"
            name="correo"
            type="email"
            autoComplete="email"
            maxLength={254}
            required
            disabled={enviando}
          />
          <Campo
            titulo="Contraseña"
            name="password"
            type="password"
            autoComplete="new-password"
            minLength={8}
            maxLength={128}
            required
            disabled={enviando}
          />
          <Campo
            titulo="Confirmar contraseña"
            name="confirmacion"
            type="password"
            autoComplete="new-password"
            minLength={8}
            maxLength={128}
            required
            disabled={enviando}
          />
          {error && (
            <p role="alert" className="error-formulario">
              {error}
            </p>
          )}
        </div>
        <div className="alta-usuario-acciones">
          <label className="campo">
            <span>Rol</span>
            <select
              aria-label="Rol"
              name="rol"
              defaultValue="cliente"
              disabled={enviando}
            >
              <option value="cliente">Cliente</option>
              <option value="trabajador">Trabajador</option>
              <option value="administrador">Administrador</option>
            </select>
          </label>
          <Boton type="submit" cargando={enviando} disabled={enviando}>
            {enviando
              ? "Enviando código al administrador..."
              : "Añadir usuario"}
          </Boton>
        </div>
      </form>
    </section>
  );
}
