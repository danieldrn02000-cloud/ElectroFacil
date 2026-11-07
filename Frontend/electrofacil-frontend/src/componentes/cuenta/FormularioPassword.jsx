import Boton from "../Boton.jsx";
import { Campo } from "../componentes.jsx";
import { useFormularioPassword } from "../../hooks/useFormularioPassword.js";

// Presentación común de las referencias, con dos pruebas de autoridad diferentes en la API.
export default function FormularioPassword({
  accion,
  cancelar,
  restablecer = false,
}) {
  const { error, enviando, enviar, cargando, autorizada } =
    useFormularioPassword(accion, restablecer);
  return (
    <section className="password-panel">
      <h1 id="titulo-password">
        {restablecer ? "Reestablece tu contraseña" : "Cambiar contraseña"}
      </h1>
      {cargando ? (
        <p role="status">Comprobando autorización...</p>
      ) : (
        <form
          className="formulario password-formulario"
          onSubmit={enviar}
          aria-labelledby="titulo-password"
          aria-busy={enviando}
        >
          {!restablecer && (
            <Campo
              titulo="Contraseña actual"
              name="actual"
              type="password"
              placeholder="Ingresa tu contraseña actual"
              autoComplete="current-password"
              maxLength={128}
              required
              disabled={enviando}
            />
          )}
          <Campo
            titulo="Nueva contraseña"
            name="nueva"
            type="password"
            placeholder={
              restablecer
                ? "Ingresa la contraseña"
                : "Ingresa la nueva contraseña"
            }
            autoComplete="new-password"
            minLength={8}
            maxLength={128}
            aria-describedby="ayuda-password"
            required
            disabled={enviando || !autorizada}
          />
          <Campo
            titulo="Confirmación de contraseña"
            name="confirmacion"
            type="password"
            placeholder="ingresa nuevamente tu contraseña"
            autoComplete="new-password"
            minLength={8}
            maxLength={128}
            aria-describedby="ayuda-password"
            required
            disabled={enviando || !autorizada}
          />
          <p id="ayuda-password">
            Ingresa al menos 8 caracteres, un número y una letra.
          </p>
          {error && (
            <p role="alert" className="error-formulario">
              {error}
            </p>
          )}
          <Boton
            type="submit"
            cargando={enviando}
            disabled={enviando || !autorizada}
          >
            {enviando
              ? restablecer
                ? "Restableciendo contraseña e iniciando sesión..."
                : "Actualizando contraseña..."
              : restablecer
                ? "Restablecer contraseña e iniciar sesión"
                : "Cambiar contraseña"}
          </Boton>
        </form>
      )}
      <Boton
        className="password-cancelar"
        disabled={enviando}
        onClick={cancelar}
      >
        Cancelar
      </Boton>
    </section>
  );
}
