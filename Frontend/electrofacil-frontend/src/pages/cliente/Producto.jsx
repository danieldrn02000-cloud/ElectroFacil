import AvisoDisponibilidad from "../../componentes/catalogo/AvisoDisponibilidad.jsx";
import Boton from "../../componentes/Boton.jsx";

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
            <h1 className="titulo-producto">{p.nombre}</h1>
            <div className="dos-columnas producto">
                {/*carga imagen grande */}
                <Imagen grande src={p.imagen} texto="Imagen" />
                <div>
                    {/*informacion detallada del producto */}
                    <div className="recuadro producto-info">
                        <p><strong>Precio:</strong> ${p.precio.toFixed(2)}</p>
                        {valor && valor !== "—" && <p><strong>Valor:</strong> {valor}</p>}
                        
                        <p><strong>Stock disponible:</strong> {p.stock}</p>
                        <p><strong></strong> <span className={`estado-producto estado-producto-${p.estado}`}>{p.estado}</span></p>
                        
                    </div>
                    
                {/*boton de añadir al carrito: ocupa el ancho de ambas columnas */}
                </div>
            </div>
             
            <AvisoDisponibilidad key={p.estado} estado={p.estado} personal={personal} />
                <Boton
                    type="button"
                    className="ancho producto-anadir"
                    disabled={p.stock <= 0 || !p.activo || (!personal && p.estado !== "disponible")}
                    onClick={() =>
                    accion(personal ? "anadir-pedido-fisico" : "anadir-carrito", p)
                    }
                >
                    {personal ? "Añadir al pedido físico" : "Añadir al carrito"}
                </Boton>

                {/*apartado para personal de la tienda */}
                    {personal && (
                        <div className="acciones">
                            <Boton className = "producto-aniadir"onClick={() => navegar("AnadirProducto", p)}>
                                Editar producto
                            </Boton>
                            <Boton onClick={() => accion("eliminar-producto", p)}>
                                Eliminar producto
                            </Boton>
                        </div>
                    )}

                {/* El documento se abre en otra pestaña solo cuando existe. */}
                        {documento && <Boton type="button" className="producto-documento"
                            onClick={() => window.open(urlArchivo(documento), "_blank", "noopener,noreferrer")}>
                            Ver documento técnico
                        </Boton>}
                <p className= "descripcion-producto"> {p.descripcion && <strong>Descripción:</strong>}</p>
                <p className="descripcion-texto">{p.descripcion}</p>
        </section>
    );
}
