import Boton from "../Boton.jsx";
// Control compartido: usa la navegación de la aplicación, no sale del sitio.
export default function BotonVolver({ onVolver, disabled = false }) {
  return (
    <Boton
      type="button"
      className="acceso-volver"
      onClick={onVolver}
      disabled={disabled}
      aria-label="Regresar a la página anterior"
      title="Regresar"
    >
      <span aria-hidden="true">‹</span>
    </Boton>
  );
}
