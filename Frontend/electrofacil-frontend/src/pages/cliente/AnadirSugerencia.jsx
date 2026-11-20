import Boton from "../../componentes/Boton.jsx";
import PaginaNoDisponible from "../../componentes/PaginaNoDisponible.jsx";
import { useEnviarSugerencia } from "../../hooks/useEnviarSugerencia.js";

// El hook coordina el envío; la página presenta el formulario y sus errores.
export default function AnadirSugerencia({ navegar, rol }) {
  const { opinion, setOpinion, error, tonoError, enviando, enviar } = useEnviarSugerencia(navegar);
  if (rol !== "cliente") return <PaginaNoDisponible />;
  return <section className="sugerencia-formulario">
    <div className="encabezado">
      <h1>¿Cómo ha sido tu experiencia con ElectroFacil?</h1>
      <Boton type="button" disabled={enviando} onClick={() => navegar("MiSesion")}>Cancelar</Boton>
    </div>
    <form onSubmit={enviar} aria-busy={enviando}>
      <label className="sugerencia-pregunta" htmlFor="opinion-sugerencia">Queremos escucharte, ¡da tu opinión sobre nuestro servicio!</label>
      <textarea id="opinion-sugerencia" name="opinion" value={opinion} required maxLength={5000}
        disabled={enviando} aria-invalid={Boolean(error)} aria-describedby={error ? 'ayuda-sugerencia error-sugerencia' : 'ayuda-sugerencia'} onChange={(evento) => setOpinion(evento.target.value)} />
      <p id="ayuda-sugerencia">Tu sugerencia es anónima. No incluyas datos personales ni utilices palabras altisonantes.</p>
      {error && (tonoError === 'peligro'
        ? <div id="error-sugerencia" className="aviso-disponibilidad aviso-rojo" role="alert"><p>{error}</p></div>
        : <p id="error-sugerencia" className="error-formulario" role="alert">{error}</p>)}
      <Boton type="submit" cargando={enviando} className="sugerencia-enviar" disabled={enviando}>{enviando ? "Enviando..." : "Enviar"}</Boton>
    </form>
  </section>;
}
