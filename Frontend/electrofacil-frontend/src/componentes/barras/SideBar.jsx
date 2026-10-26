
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
}) {
  return (
    <aside className={`sidebar ${abierta ? "": "cerrada"} `}>
    <div id="contenido-sidebar" hidden = {!abierta}>
        <nav aria-label = "lista de categorías">
          <EstadoCategorias cargandoCategorias={cargandoCategorias} errorCategorias={errorCategorias} reintentarCategorias={reintentarCategorias} />
          {!cargandoCategorias && !errorCategorias && categorias.length === 0 && <p>No hay categorías disponibles.</p>}
          {
            categorias.map((c) => (
              <button key={c.id} onClick={() => navegar("Categoria", c)} >
                {c.nombre}
              </button>
          ))}
        </nav>
        
        <button
          className="sesion"
          onClick={() => navegar(sesion ? "Principal" : "MiSesion")}
        >
          {sesion ? "Volver a la pagina principal": "Mi Sesión"}
        </button>
      </div>

      <button className="alternar"
        aria-label={abierta? "ocultar catálogo" : "mostrar catálogo"}
        aria-expanded = {abierta}
        aria-controls = "contenido-sidebar"
        onClick={alternar}
      >
        {abierta ? "<" : ">"}
      </button>
    </aside>
  );
}
