//pagina principal, en donde cargaremos las categorias
export default function Principal({ categorias, navegar, rol }) {
    return (
        <>
        {/* Acceso de gestión exclusivo del personal, separado de la lista desplazable. */}
        {["trabajador", "administrador"].includes(rol) && <div className="catalogo-herramientas">
            <button onClick={() => navegar("AnadirCategoria")}>Añadir categoría</button>
        </div>}
        <div className="catalogos" tabIndex={0} role="region" aria-label="Categorías">
            {categorias.length === 0 && <p>No hay categorías disponibles.</p>}
            {categorias.map((c) => (
                <button key={c.id} onClick={() => navegar("Categoria", c)}>
            {c.nombre}
                </button>
            ))}
    </div>
        </>
    );
}
