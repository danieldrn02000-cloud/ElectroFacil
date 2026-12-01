import Boton from "../../componentes/Boton.jsx";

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
                <Boton onClick={() => navegar("AnadirProducto", todos ? null : { categoria_id: seleccion.id })}>
                    Nuevo producto
                </Boton>
                {!todos && <><Boton onClick={() => navegar("AnadirCategoria", seleccion)}>
                Editar categoría
                </Boton>
                <Boton onClick={() => accion("eliminar-categoria", seleccion)}>
                Eliminar categoría
                </Boton>
                </>}
            </>
            )}
        </div>

        {/*Se recorre la lista y se carga imagen e info basica de cada producto*/ }
        <div className="productos" tabIndex={0} role="region" aria-label="Productos">
        {lista.map((p) => (
            <Boton
                className="tarjeta"
                key={p.id}
                onClick={() => navegar("Producto", p)}
            >
                <Imagen src={p.imagen} />
                <span className="producto-nombre">{p.nombre}</span>
                <span> <strong className={`estado-producto estado-producto-${p.estado}`}>{p.estado}</strong></span>
                <span>${p.precio.toFixed(2)}</span>
            </Boton>
        ))}
        </div>
        {/*Si lista no tiene nada, lo indica en la pantalla*/ }
        {!lista.length && <p>No hay productos.</p>}
    </>
    );
}
