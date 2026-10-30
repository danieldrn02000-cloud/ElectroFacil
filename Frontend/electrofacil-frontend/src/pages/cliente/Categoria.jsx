
import { Imagen } from "../../componentes/componentes.jsx";
export default function Categoria({
    seleccion,
    productos,
    navegar,
    accion,
    personal = false,
    busqueda = "",
    todos = false,
}) {
    //carga los productos de la cateogoría y los guarda en lista
    const lista = productos.filter((p) =>
        busqueda  //si busqueda tiene texto, conserva los productos cuyo nombre contiene ese texto, si no carga los productos de la
    //categoria
        ? p.nombre.toLowerCase().includes(busqueda.toLowerCase())
        : todos || p.categoria_id === seleccion.id,
    );

    return (
    <>
        <div className="encabezado">
            <h1>{busqueda ? `Buscar: ${busqueda}` : seleccion.nombre}</h1>

            {/*Si es trabajador, le sale su panel correspondiente*/ }
            {personal && (
            <>
                <button onClick={() => navegar("AnadirProducto")}>Nuevo producto</button>
                {!todos && <><button onClick={() => navegar("AnadirCategoria", seleccion)}>
                Editar categoría
                </button>
                <button onClick={() => accion("eliminar-categoria", seleccion)}>
                Eliminar categoría
                </button>
                </>}
            </>
            )}
        </div>

        {/*Se recorre la lista y se carga imagen e info basica de cada producto*/ }
        <div className="productos" tabIndex={0} role="region" aria-label="Productos">
        {lista.map((p) => (
            <button
                className="tarjeta"
                key={p.id}
                onClick={() => navegar("Producto", p)}
            >
                <Imagen src={p.imagen} />
                <span>{p.nombre}</span>
                <span>Disponibles: {p.stock}</span>
                <span>${p.precio}</span>
            </button>
        ))}
        </div>
        {/*Si lista no tiene nada, lo indica en la pantalla*/ }
        {!lista.length && <p>No hay productos.</p>}
    </>
    );
}
