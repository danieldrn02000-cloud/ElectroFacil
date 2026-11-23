import Boton from "../Boton.jsx";
import IconoCategoria from "../catalogo/IconoCategoria.jsx";

import EstadoCategorias from "../EstadoCategorias.jsx";

export default function SideBar({
  abierta,
  alternar,
  categorias,
  navegar,
  sesion,
  cargandoCategorias,
  errorCategorias,
  reintentarCategorias,
  categoriaSeleccionada,
}) {
  const categoriasVisibles = categorias.filter((c) => c.activa !== false);
  return (
    <aside
      className={`sidebar ${abierta ? "" : "cerrada"} `}
      aria-label="Catálogo lateral"
    >
      <div id="contenido-sidebar" inert={!abierta} aria-hidden={!abierta}>
        {/* Solo la lista se desplaza; Mi sesión permanece accesible al pie. */}
        <nav aria-label="lista de categorías" tabIndex={0}>
          <EstadoCategorias
            compacto
            cargandoCategorias={cargandoCategorias}
            errorCategorias={errorCategorias}
            reintentarCategorias={reintentarCategorias}
          />
          {!cargandoCategorias &&
            !errorCategorias &&
            categoriasVisibles.length === 0 && (
              <p>No hay categorías disponibles.</p>
            )}
            
          {categoriasVisibles.map((c) => (
            <Boton
              type="button"
              className={`categoria-sidebar${String(c.id) === String(categoriaSeleccionada) ? " categoria-seleccionada" : ""}`}
              aria-current={
                String(c.id) === String(categoriaSeleccionada)
                  ? "true"
                  : undefined
              }
              key={c.id}
              onClick={() => navegar("Categoria", c)}
            >
              <span className="categoria-icono-marco">
                <IconoCategoria referencia={c.icono_url} />
              </span>
              <span>{c.nombre}</span>
            </Boton>
          ))}
        </nav>

        <Boton
          type="button"
          className="sesion"
          onClick={() => navegar(sesion ? "Principal" : "MiSesion")}
        >
          {sesion ? "Volver a la pagina principal" : "Mi Sesión"}
        </Boton>
      </div>

      <Boton
        type="button"
        className="alternar"
        aria-label={abierta ? "ocultar catálogo" : "mostrar catálogo"}
        aria-expanded={abierta}
        aria-controls="contenido-sidebar"
        onClick={alternar}
      >
        {abierta ? "<" : ">"}
      </Boton>
    </aside>
  );
}
