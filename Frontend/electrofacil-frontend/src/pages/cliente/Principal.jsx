//pagina principal, en donde cargaremos las categorias
export default function Principal({ categorias, navegar }) {
    return (
        <div className="catalogos" tabIndex={0} role="region" aria-label="Categorías">
            {categorias.length === 0 && <p>No hay categorías disponibles.</p>}
            {categorias.map((c) => (
                <button key={c.id} onClick={() => navegar("Categoria", c)}>
            {c.nombre}
                </button>
            ))}
    </div>
    );
}
