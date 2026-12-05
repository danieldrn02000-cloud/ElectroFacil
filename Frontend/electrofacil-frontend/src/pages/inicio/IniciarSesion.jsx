import CampoContrasena from "../../componentes/acceso/CampoContrasena.jsx";
import Boton from "../../componentes/Boton.jsx";
import { Acceso, Campo } from "../../componentes/componentes.jsx";
import AvisoIntentos from "../../componentes/acceso/AvisoIntentos.jsx";
import { useInicioSesion } from "../../hooks/useInicioSesion.js";

export default function IniciarSesion({ navegar, volver, accion }) {
  const { error, enviando, recuperando, enviar, recuperar, bloqueado, segundosRestantes, intentosRestantes } = useInicioSesion(accion);

  // Presentación del formulario; validación y envío viven en el hook.
  return (
    <Acceso imagen={3} titulo="INICIO DE SESIÓN" className="acceso-inicio" onVolver={volver} bloqueoVolver={enviando}>
      <form className="formulario inicio-sesion" onSubmit={enviar} aria-labelledby="titulo-acceso" aria-busy={enviando}>
        <Campo
          titulo="Registro" name="registro"
          placeholder="Registro institucional"
          inputMode="numeric"
          required
          autoComplete="username"
          disabled={enviando}
        />
        <CampoContrasena
          titulo="Contraseña" name="password"
          placeholder="Contraseña"
          required
          autoComplete="current-password"
          disabled={enviando}
        />

        {/* La recuperación envía un código al usuario identificado por el registro escrito. */}
        <Boton type="button" className="enlace recuperar-contrasena" onClick={recuperar} cargando={recuperando} disabled={enviando}>
          {recuperando ? "Enviando código..." : "¿Olvidaste tu contraseña?"}
        </Boton>

        {error && <p className="error-formulario" role="alert">{error}</p>}
        <AvisoIntentos bloqueado={bloqueado} segundosRestantes={segundosRestantes} intentosRestantes={intentosRestantes} />
        <Boton type="submit" cargando={enviando && !recuperando} disabled={enviando || bloqueado}>
          {bloqueado ? "INICIO DE SESIÓN BLOQUEADO" : enviando && !recuperando ? "INICIANDO SESIÓN..." : "INICIAR SESIÓN"}
        </Boton>
      </form>

      {/* Enlace secundario centrado con el mismo ancho del formulario. */}
      <Boton type="button" className="enlace acceso-registro" onClick={() => navegar("Registro")} disabled={enviando}>
        ¿No tienes cuenta aún? Crea una
      </Boton>
    </Acceso>
  );
}
