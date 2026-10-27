import { Acceso, Campo } from "../../componentes/componentes.jsx";
import AvisoIntentos from "../../componentes/acceso/AvisoIntentos.jsx";
import { useInicioSesion } from "../../hooks/useInicioSesion.js";

export default function IniciarSesion({ navegar, volver, accion }) {
  const { error, enviando, enviar, bloqueado, segundosRestantes, intentosRestantes } = useInicioSesion(accion);

  // Presentación del formulario; validación y envío viven en el hook.
  return (
    <Acceso titulo="INICIO DE SESIÓN" className="acceso-inicio" onVolver={volver} bloqueoVolver={enviando}>
      <form className="formulario inicio-sesion" onSubmit={enviar} aria-labelledby="titulo-acceso" aria-busy={enviando}>
        <Campo
          name="registro"
          placeholder="Registro"
          inputMode="numeric"
          required
          autoComplete="username"
          disabled={enviando}
        />
        <Campo
          name="password"
          placeholder="Contraseña"
          type="password"
          required
          autoComplete="current-password"
          disabled={enviando}
        />

        {/* La recuperación conserva su lugar visual; su flujo se conectará por separado. */}
        <button type="button" className="enlace recuperar-contrasena" onClick={() => accion("recuperar-contrasena")} disabled={enviando}>
          ¿Olvidaste tu contraseña?
        </button>

        {error && <p className="error-formulario" role="alert">{error}</p>}
        <AvisoIntentos bloqueado={bloqueado} segundosRestantes={segundosRestantes} intentosRestantes={intentosRestantes} />
        <button type="submit" disabled={enviando || bloqueado}>
          {bloqueado ? "INICIO DE SESIÓN BLOQUEADO" : enviando ? "INICIANDO SESIÓN..." : "INICIAR SESIÓN"}
        </button>
      </form>

      {/* Enlace secundario centrado con el mismo ancho del formulario. */}
      <button type="button" className="enlace acceso-registro" onClick={() => navegar("Registro")} disabled={enviando}>
        ¿No tienes cuenta aún? Crea una
      </button>
    </Acceso>
  );
}
