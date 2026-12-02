import Boton from "../../componentes/Boton.jsx";
import IconoCategoria from "../../componentes/catalogo/IconoCategoria.jsx";
//pagina principal, en donde cargaremos las categorias
export default function Principal({ categorias, navegar, rol }) {
  return (
    <>
    <h1>¡Bienvenido a Electro<strong>Fácil</strong>!</h1>
      {/* Acceso de gestión exclusivo del personal, separado de las categorías. */}
      {["trabajador", "administrador"].includes(rol) && (
        <div className="catalogo-herramientas">
          <Boton onClick={() => navegar("AnadirCategoria")}>
            Añadir categoría
          </Boton>
        </div>
      )}
      <div
        className="catalogos"
        tabIndex={0}
        role="region"
        aria-label="Categorías"
      >
        {categorias.length === 0 && <p>No hay categorías disponibles.</p>}
        {categorias.map((c) => (
          <Boton key={c.id} onClick={() => navegar("Categoria", c)}>
            <span className="categoria-icono-marco">
              <IconoCategoria referencia={c.icono_url} />
            </span>
            <span className="categoria-etiqueta">{c.nombre}</span>
          </Boton>
        ))}
      </div>
    </>
  );
}
