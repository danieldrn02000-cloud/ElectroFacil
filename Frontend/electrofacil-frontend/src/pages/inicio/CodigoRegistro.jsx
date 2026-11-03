import { Acceso, Campo } from "../../componentes/componentes.jsx";
import Boton from "../../componentes/Boton.jsx";
import { useCodigoRegistro } from "../../hooks/useCodigoRegistro.js";

// Quinta ilustración y distribución de la captura; validar no vuelve a enviar la contraseña.
export default function CodigoRegistro({ accion, navegar, flujo = "registro" }) {
  const { pendiente, codigo, setCodigo, error, cargando, validando, reenviando, segundos, enviar, reenviar } = useCodigoRegistro(accion, flujo);
  const ocupado = validando || reenviando;
  
  return (
    <Acceso
      imagen={5}
      titulo="INGRESA EL CÓDIGO QUE TE ENVIAMOS A TU CORREO"
      className="acceso-codigo"
    >
      {cargando ? (
        <p role="status">Recuperando registro pendiente...</p>
      ) : pendiente ? (
        <>
          <p className="correo-verificacion">Enviado a {pendiente.correo}</p>
          {pendiente.descripcion && <p className="correo-verificacion">{pendiente.descripcion}</p>}
          <form
            className="formulario codigo-registro"
            onSubmit={enviar}
            aria-busy={validando}
          >
            <Campo
              titulo="Código de verificación"
              name="codigo"
              autoComplete="one-time-code"
              inputMode="numeric"
              placeholder="XXX - XXX"
              value={
                codigo.length > 3
                  ? `${codigo.slice(0, 3)} - ${codigo.slice(3)}`
                  : codigo
              }
              maxLength={9}
              required
              disabled={ocupado}
              onChange={(evento) =>
                setCodigo(evento.target.value.replace(/\D/g, "").slice(0, 6))
              }
            />
            <Boton
              type="button"
              className="reenviar-codigo"
              onClick={reenviar}
              cargando={reenviando}
              disabled={ocupado || segundos > 0}
            >
              {reenviando
                ? "Reenviando código..."
                : segundos > 0
                  ? `Reenviar código en ${segundos} s`
                  : "¿No te aparece el código? Reenviar código"}
            </Boton>
            {error && (
              <p role="alert" className="error-formulario">
                {error}
              </p>
            )}
            <Boton type="submit" cargando={validando} disabled={ocupado}>
              {validando
                ? flujo === "registro" ? "VALIDANDO CÓDIGO / INICIANDO SESIÓN..." : "VALIDANDO CÓDIGO..."
                : "VALIDAR CÓDIGO"}
            </Boton>
          </form>
        </>
      ) : (
        <>
          <p role="alert" className="error-formulario">
            {error}
          </p>
          <Boton onClick={() => navegar(flujo === "alta" ? "Usuarios" : flujo === "recuperacion" ? "IniciarSesion" : "Registro", null, true)}>
            Volver
          </Boton>
        </>
      )}
    </Acceso>
  );
}
