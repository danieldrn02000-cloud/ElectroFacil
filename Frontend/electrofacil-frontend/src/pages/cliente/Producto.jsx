
import { Imagen } from "../../componentes/componentes.jsx";
import { urlArchivo } from "../../services/clienteHttp.js";
export default function Producto({
    seleccion: p,
    navegar,
    accion,
    personal = false,
}) {
    return (
        <>
            <h1>{p.nombre}</h1>
            <div className="dos-columnas producto">
                {/*carga imagen grande */}
                <Imagen grande src={p.imagen} texto="Imagen" />
                <div>
                    {/*informacion detallada del producto */}
                    <div className="recuadro">
                        <p>Precio: ${p.precio}</p>
                        <p>Valor: {p.valor}</p>
                        <p>Descripción: {p.descripcion}</p>
                        <p>Stock disponible: {p.stock}</p>
                        <p>Estado del producto: {p.estado}</p>
                        {p.doc_tecnico_url && <p><a href={urlArchivo(p.doc_tecnico_url)} target="_blank" rel="noopener noreferrer">Ver documento técnico (PDF)</a></p>}
                    </div>
                    
                    {/*apartado para personal de la tienda */}
                    {personal && (
                        <div className="acciones">
                            <button onClick={() => navegar("AnadirProducto", p)}>
                                Editar producto
                            </button>
                            <button onClick={() => accion("eliminar-producto", p)}>
                                Eliminar producto
                            </button>
                        </div>
                    )}
                
                {/*boton de añadir al carrito */}
                <button
                    className="ancho"
                    onClick={() =>
                    accion(personal ? "anadir-pedido-fisico" : "anadir-carrito", p)
                    }
                >
                    {personal ? "Añadir al pedido físico" : "Añadir al carrito"}
                </button>
                </div>
            </div>
        </>
    );
}
