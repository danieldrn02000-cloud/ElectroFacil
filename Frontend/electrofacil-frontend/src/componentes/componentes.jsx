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
export function Acceso({ children, onVolver, bloqueoVolver = false, titulo, className = "" }) {
    return (
    <main className={`acceso ${className}`}>
        {/* Marco compartido de acceso, registro e inicio de sesión. */}
        {onVolver && <BotonVolver onVolver={onVolver} disabled={bloqueoVolver} />}
        <Imagen grande texto="imagen de componente electrónico moderno" />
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
        <button key={pagina} onClick={() => navegar(pagina)}>
            {texto}
        </button>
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
            <article className="fila" key={p.id}>
                {personal ? (
                    <div className="identificador"># {p.id}</div>
                ) : (
                    <button
                        className="identificador"
                        onClick={() => accion("ver-qr", p)}
                    >
                        Ver QR
                    </button>
                )}
                <div>
                    <strong>{p.fecha}</strong>
                    <p>Productos: {(p.detalles ?? []).map((d) => d.nombre).join(", ")}</p>
                <p>
                    {reembolso ? "Total a reembolsar" : "Total"}: ${p.total}
                </p>
                </div>
                <div>
                    <strong>{p.estado}</strong>
                    <button
                        onClick={() =>
                        navegar(reembolso ? "DetalleReembolso" : "DetallePedido", p)
                        }
                    >
                        detalles del {reembolso ? "reembolso" : "pedido"}
                    </button>
                </div>
            </article>
        ))}
        {!items.length && <p className={personal ? "estado-lista" : undefined}>No hay resultados.</p>}
    </div>
    );
}

//Recibe una lista de detalles y muestra cada uno como una fila son su imagen e info
export function Lineas({ detalles, textoAccion, accion }) {
    return (
    <div className="lista" tabIndex={0} role="region" aria-label="Detalles de productos">
        {detalles.map((d, i) => (
        <article className="fila" key={d.id}>
            <Imagen src={d.imagen} />
            <div>
                <p>{d.nombre}</p>
                <p>Cantidad: {d.cantidad}</p>
            </div>
            <div>
                <p>Subtotal: ${d.subtotal}</p>
                <button onClick={() => accion(d, i)}>
                    {typeof textoAccion === "function" ? textoAccion(i) : textoAccion}
                </button>
            </div>
        </article>
        ))}
    </div>
    );
}
