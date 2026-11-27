import { useEffect, useRef } from "react";
import Boton from "../Boton.jsx";
import IconoCategoria from "../catalogo/IconoCategoria.jsx";
import EstadoCategorias from "../EstadoCategorias.jsx";

function ListaCategorias({
  categorias,
  elegirCategoria,
  cargandoCategorias,
  errorCategorias,
  reintentarCategorias,
  categoriaSeleccionada,
}) {
  const categoriasVisibles = categorias.filter((c) => c.activa !== false);

  return (
    <nav className="lista-categorias" aria-label="Lista de categorías" tabIndex={0}>
      <EstadoCategorias
        compacto
        cargandoCategorias={cargandoCategorias}
        errorCategorias={errorCategorias}
        reintentarCategorias={reintentarCategorias}
      />
      {!cargandoCategorias && !errorCategorias && categoriasVisibles.length === 0 && (
        <p>No hay categorías disponibles.</p>
      )}
      {categoriasVisibles.map((categoria) => {
        const seleccionada = String(categoria.id) === String(categoriaSeleccionada);
        return (
          <Boton
            type="button"
            className={`categoria-sidebar${seleccionada ? " categoria-seleccionada" : ""}`}
            aria-current={seleccionada ? "true" : undefined}
            key={categoria.id}
            onClick={() => elegirCategoria(categoria)}
          >
            <span className="categoria-icono-marco">
              <IconoCategoria referencia={categoria.icono_url} />
            </span>
            <span>{categoria.nombre}</span>
          </Boton>
        );
      })}
    </nav>
  );
}

export default function SideBar({ abierta, alternar, navegar, sesion, ...categorias }) {
  return (
    <aside
      className={`sidebar${abierta ? "" : " cerrada"}`}
      aria-label="Catálogo lateral"
    >
      <div id="contenido-sidebar" inert={!abierta} aria-hidden={!abierta}>
        <ListaCategorias
          {...categorias}
          elegirCategoria={(categoria) => navegar("Categoria", categoria)}
        />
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

export function MenuCategoriasMovil({ abierto, cerrar, rol, pedidoListo, navegar, ...categorias }) {
  const referencia = useRef(null);

  useEffect(() => {
    const dialogo = referencia.current;
    const pantallaMovil = window.matchMedia("(max-width: 700px)");

    function sincronizar() {
      if (abierto && pantallaMovil.matches) {
        if (!dialogo.open) dialogo.showModal();
      } else if (dialogo.open) {
        dialogo.close();
      }
    }

    sincronizar();
    pantallaMovil.addEventListener("change", sincronizar);
    return () => pantallaMovil.removeEventListener("change", sincronizar);
  }, [abierto]);

  return (
    <dialog
      ref={referencia}
      id="menu-categorias-movil"
      className="menu-categorias-movil"
      aria-labelledby="titulo-categorias-movil"
      onCancel={(evento) => evento.preventDefault()}
    >
      <header className="encabezado-menu-movil">
        <h2 id="titulo-categorias-movil">Categorías</h2>
        <Boton type="button" aria-label="Cerrar categorías" onClick={cerrar}>
          ×
        </Boton>
      </header>
      <ListaCategorias
        {...categorias}
        elegirCategoria={(categoria) => {
          navegar("Categoria", categoria);
          cerrar();
        }}
      />
      <footer className="accesos-menu-movil">
        <Boton type="button" className="acceso-sesion-movil" onClick={() => navegar("MiSesion")}>
          Mi sesión
        </Boton>
        {rol === "cliente" ? (
          <Boton type="button" className="acceso-pedidos-movil" onClick={() => navegar("MisPedidos")}>
            {pedidoListo ? "Mis pedidos · Listo para recoger" : "Mis pedidos"}
          </Boton>
        ) : (
          <Boton type="button" onClick={() => navegar("Panel")}>Panel del {rol}</Boton>
        )}
      </footer>
    </dialog>
  );
}
