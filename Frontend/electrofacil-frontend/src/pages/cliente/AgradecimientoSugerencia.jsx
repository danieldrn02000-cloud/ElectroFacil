import PaginaNoDisponible from "../../componentes/PaginaNoDisponible.jsx";

// Confirmación posterior a una respuesta exitosa del backend; sin reenviar el formulario.
export default function AgradecimientoSugerencia({ navegar, rol }) {
  if (rol !== "cliente") return <PaginaNoDisponible />;
  return <section className="sugerencia-agradecimiento">
    <h1>¡Gracias por compartirnos lo que piensas!</h1>
    <p>Tu opinión nos ayuda a brindar un mejor servicio a la comunidad estudiantil.</p>
    <button type="button" onClick={() => navegar("Principal")}>Volver al panel principal</button>
  </section>;
}
