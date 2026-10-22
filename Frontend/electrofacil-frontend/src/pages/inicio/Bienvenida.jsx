
import { Acceso } from "../../componentes/componentes.jsx";
export default function Bienvenida({ navegar, volver }) {
  return (
    <Acceso onVolver={volver}>
      <h1>Bienvenido!</h1>
      <h2>¿Qué es ElectroFacil?</h2>
      <p>
        bla bla bla bla
        <br />
        bla bla
        <br />
        bla bla
      </p>
      <button
        className="siguiente"
        aria-label="Continuar"
        onClick={() => navegar("Acceso")}
      >
        →
      </button>
    </Acceso>
  );
}
