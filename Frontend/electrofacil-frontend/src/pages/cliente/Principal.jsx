import Boton from "../../componentes/Boton.jsx";
import IconoCategoria from "../../componentes/catalogo/IconoCategoria.jsx";
//pagina principal, en donde cargaremos las categorias
export default function Principal({ categorias, navegar, rol }) {
    return (
        <>
        {/* Acceso de gestión exclusivo del personal, separado de la lista desplazable. */}
        {["trabajador", "administrador"].includes(rol) && <div className="catalogo-herramientas">
            <Boton onClick={() => navegar("AnadirCategoria")}>Añadir categoría</Boton>
        </div>}
        <div className="catalogos" tabIndex={0} role="region" aria-label="Categorías">
            {categorias.length === 0 && <p>No hay categorías disponibles.</p>}
            {categorias.map((c) => (
                <Boton key={c.id} onClick={() => navegar("Categoria", c)}>
            <IconoCategoria referencia={c.icono_url} />{c.nombre}
                </Boton>
            ))}
    </div>
        </>
    );
}
