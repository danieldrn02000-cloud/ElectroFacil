//pagina principal, en donde cargaremos las categorias
export default function Principal({ categorias, navegar }) {
    return (
        <div className="catalogos">
            {categorias.length === 0 && <p>No hay categorías disponibles.</p>}
            {categorias.map((c) => (
                <button key={c.id} onClick={() => navegar("Categoria", c)}>
            {c.nombre}
                </button>
            ))}
    </div>
    );
}
