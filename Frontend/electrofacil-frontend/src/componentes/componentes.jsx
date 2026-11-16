import Boton from "./Boton.jsx";
import TarjetaConFecha from "./TarjetaConFecha.jsx";
import { imagenesAcceso } from "../app/recursosVisuales.js";
import BotonVolver from "./acceso/BotonVolver.jsx";
import { urlArchivo } from "../services/clienteHttp.js";
export function Imagen({ src, texto = "imagen del producto", grande = false }) {
    return src ? (
    <img
        className={grande ? "imagen grande" : "imagen"}
        src={urlArchivo(src)}
        alt={texto}
    />
    ) : (
    <div className={grande ? "imagen grande" : "imagen"}>{texto}</div>
    );
}
export function Campo({ titulo, ...props }) {
    return (
    <label className="campo">
        {titulo && <span>{titulo}</span>}
        <input
        aria-label={titulo || props.placeholder || props.name}
        {...props}
        />
    </label>
    );
}

//esta funcion recibe la propieda children, que representa el contenido escrito dentro las etiquetas <acceso>
export function Acceso({ children, onVolver, bloqueoVolver = false, titulo, className = "", imagen = 1 }) {
    return (
    <main className={`acceso ${className}`}>
        {/* Marco compartido de acceso, registro e inicio de sesión. */}
        {onVolver && <BotonVolver onVolver={onVolver} disabled={bloqueoVolver} />}
        <div className="acceso-ilustracion">{imagenesAcceso[imagen] ? <img src={imagenesAcceso[imagen]} alt="Componente electrónico" /> : <span>ElectroFacil</span>}</div>
        <section className={titulo ? "acceso-panel-con-titulo" : undefined}>
            {/* Título compartido, alineado con el centro del formulario. */}
            {titulo && <h1 id="titulo-acceso" className="acceso-titulo">{titulo}</h1>}
            {children}
        </section>
        </main>
    );
}

export function Menu({ items, navegar }) {
    return (
    <div className="menu">
        {items.map(([texto, pagina]) => (
        <Boton key={pagina} onClick={() => navegar(pagina)}>
            {texto}
        </Boton>
        ))}
    </div>
    );
}

export function Filtros({
    titulo,
    fecha,
    estado,
    setFecha,
    setEstado,
    franja, setFranja, franjas = [],
    estados = ["pendiente", "listo", "entregado", "cancelado"],
}) {
    return (
    <div className="encabezado filtros-operaciones">
        <h1>{titulo}</h1>
        <Campo
        titulo="Fecha"
        type="date"
        value={fecha}
        onChange={(e) => setFecha(e.target.value)}
        />
        {setFranja && <label className="campo"><span>Franja de recolección</span>
            <select aria-label="Franja de recolección" value={franja} onChange={(e) => setFranja(e.target.value)}>
                <option value="">Todas</option>
                {franjas.map((valor) => <option key={valor} value={valor}>{valor}</option>)}
            </select>
        </label>}
        <label>
        Estado
        <select aria-label="Estado" value={estado} onChange={(e) => setEstado(e.target.value)}>
            <option value="">Todos</option>
            {estados.map((x) => (
            <option key={x} value={x}>
                {x.toUpperCase()}
            </option>
            ))}
        </select>
        </label>
    </div>
    );
}
export function ListaOperaciones({
    items,
    reembolso = false,
    personal = false,
    navegar,
    accion,
}) {
    return (
    <div className={`lista ${personal ? "operaciones-lista" : ""}`} tabIndex={0} role="region" aria-label="Lista de operaciones">
        {items.map((p) => (
            <TarjetaConFecha key={p.id} fecha={p.fechaCompleta || p.fecha || "No disponible"} fechaIso={p.creado_en}>
                <div>
                    {personal && <p>ID: #{p.id}</p>}
                    <p>Productos: {(p.detalles ?? []).map((d) => d.nombre).join(", ")}</p>
                <p>
                    {reembolso ? "Total a reembolsar" : "Total"}: ${p.total.toFixed(2)}
                </p>
                    <p>Estado {reembolso ? "del reembolso" : "del pedido"}: <strong>{p.estado}</strong></p>
                </div>
                <div className="registro-acciones">
                    {!personal && <Boton onClick={() => accion("ver-qr", p)}>Ver QR</Boton>}
                    <Boton
                        onClick={() =>
                        navegar(reembolso ? "DetalleReembolso" : "DetallePedido", p)
                        }
                    >
                        Ver detalles del {reembolso ? "reembolso" : "pedido"}
                    </Boton>
                </div>
            </TarjetaConFecha>
        ))}
        {!items.length && <p className={personal ? "estado-lista" : undefined}>No hay resultados.</p>}
    </div>
    );
}

//Recibe una lista de detalles y muestra cada uno como una fila son su imagen e info
export function Lineas({ detalles, textoAccion, accion, className = "" }) {
    return (
    <div className={`lista ${className}`} tabIndex={0} role="region" aria-label="Detalles de productos">
        {detalles.map((d, i) => (
        <article className="fila" key={d.id}>
            <Imagen src={d.imagen} />
            <div className="linea-informacion">
                <p>{d.nombre}</p>
                <p>Cantidad: {d.cantidad}</p>
            </div>
            <div className="linea-acciones">
                <p>Subtotal: ${d.subtotal.toFixed(2)}</p>
                {textoAccion && <Boton onClick={() => accion(d, i)}>
                    {typeof textoAccion === "function" ? textoAccion(i) : textoAccion}
                </Boton>}
            </div>
        </article>
        ))}
    </div>
    );
}
