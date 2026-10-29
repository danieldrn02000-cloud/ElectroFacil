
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
    <aside className={`sidebar ${abierta ? "": "cerrada"} `} aria-label="Catálogo lateral">
    <div id="contenido-sidebar" hidden = {!abierta}>
        {/* Solo la lista se desplaza; Mi sesión permanece accesible al pie. */}
        <nav aria-label = "lista de categorías" tabIndex={0}>
          <EstadoCategorias cargandoCategorias={cargandoCategorias} errorCategorias={errorCategorias} reintentarCategorias={reintentarCategorias} />
          {!cargandoCategorias && !errorCategorias && categorias.length === 0 && <p>No hay categorías disponibles.</p>}
          {
            categorias.map((c) => (
              <button type="button" className="categoria-sidebar" key={c.id} onClick={() => navegar("Categoria", c)} >
                {c.nombre}
              </button>
          ))}
        </nav>
        
        <button
          type="button"
          className="sesion"
          onClick={() => navegar(sesion ? "Principal" : "MiSesion")}
        >
          {sesion ? "Volver a la pagina principal": "Mi Sesión"}
        </button>
      </div>

      <button type="button" className="alternar"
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
