import Boton from "../../componentes/Boton.jsx";

// Lista informativa obtenida de la tabla explícita de exclusiones, sin datos ficticios.
export default function CategoriasSinGarantia({
  categoriasSinGarantia = [],
  volver,
}) {
  return (
    <section>
      <div className="encabezado">
        <h1>Lista de categorías sin garantía</h1>
        <Boton onClick={volver}>Regresar</Boton>
      </div>
      {categoriasSinGarantia.map((c) => (
        <article className="categoria-sin-garantia" key={c.id}>
          <strong>{c.nombre}</strong>
        </article>
      ))}
      {!categoriasSinGarantia.length && (
        <p>No hay categorías registradas sin garantía.</p>
      )}
    </section>
  );
}
