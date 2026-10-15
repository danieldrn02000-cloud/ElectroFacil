//pagina principal, en donde cargaremos las categorias
export default function Principal({ categorias, navegar }) {
    return (
        <div className="catalogos">
            {categorias.map((c) => (
                <button key={c.id} onClick={() => navegar("Categoria", c)}>
            {c.nombre}
                </button>
            ))}
    </div>
    );
}
