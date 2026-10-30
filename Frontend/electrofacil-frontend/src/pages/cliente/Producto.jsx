
import { Imagen } from "../../componentes/componentes.jsx";
import { urlArchivo } from "../../services/clienteHttp.js";
export default function Producto({
    seleccion: p,
    navegar,
    accion,
    personal = false,
}) {
    const valor = String(p.valor ?? "").trim();
    const documento = String(p.doc_tecnico_url ?? "").trim();
    return (
        <section className="detalle-producto">
            <h1>{p.nombre}</h1>
            <div className="dos-columnas producto">
                {/*carga imagen grande */}
                <Imagen grande src={p.imagen} texto="Imagen" />
                <div>
                    {/*informacion detallada del producto */}
                    <div className="recuadro producto-info">
                        <p>Precio: ${p.precio}</p>
                        {valor && valor !== "—" && <p>Valor: {valor}</p>}
                        <p>Descripción: {p.descripcion}</p>
                        <p>Stock disponible: {p.stock}</p>
                        <p>Estado del producto: {p.estado}</p>
                        {/* El documento se abre en otra pestaña solo cuando existe. */}
                        {documento && <button type="button" className="producto-documento"
                            onClick={() => window.open(urlArchivo(documento), "_blank", "noopener,noreferrer")}>
                            Ver documento técnico
                        </button>}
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
                </div>
            </div>
                
                {/*boton de añadir al carrito: ocupa el ancho de ambas columnas */}
                <button
                    type="button"
                    className="ancho producto-anadir"
                    onClick={() =>
                    accion(personal ? "anadir-pedido-fisico" : "anadir-carrito", p)
                    }
                >
                    {personal ? "Añadir al pedido físico" : "Añadir al carrito"}
                </button>
        </section>
    );
}
