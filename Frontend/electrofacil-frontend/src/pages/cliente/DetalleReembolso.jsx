import Boton from "../../componentes/Boton.jsx";
import { useState } from "react";
import { Imagen, Lineas } from "../../componentes/componentes.jsx";
import MotivoRechazo from "../../componentes/MotivoRechazo.jsx";

export default function DetalleReembolso({ seleccion: p, accion, personal = false }) {
    // Estado exclusivo del diálogo; no cambia el reembolso ni sus productos.
    const [rechazo, setRechazo] = useState(null);
    return <section className="interfaz">
        <h1>Reembolso #{p.id}</h1>
        <div className="resumen-operacion">
            <div>
                <p>Fecha de solicitud: {p.fecha}</p><p>Motivo: {p.motivo}</p>
                {personal && <p>Aprobado por: {p.aprobado ?? "—"}</p>}
                <p>Reembolsado en: {p.reembolsado ?? "—"}</p>
            </div>
            <div>{personal ? <>
                <p>Estado del pedido: {p.estadoPedido ?? "—"}</p>
                <p>Estado del pago: {p.pago ?? "—"}</p><p>Método de pago: {p.metodo ?? "—"}</p>
                <div className="acciones">
                    <Boton onClick={() => accion("aceptar-reembolso", p)}>Aceptar todo</Boton>
                    <Boton onClick={() => setRechazo({ reembolso: p })}>Denegar todo</Boton>
                </div>
            </> : <><p>Estado del reembolso: {p.estado}</p><p>Total a reembolsar: ${p.total}</p></>}</div>
        </div>
        {personal ? <div className="lista operaciones-lista">
            {(p.detalles ?? []).map((d) => <article className="fila reembolso-producto" key={d.id}>
                <Imagen src={d.imagen} />
                <div><strong>{d.nombre}</strong><p>Cantidad: {d.cantidad}</p></div>
                <div><p>Subtotal: ${d.subtotal}</p><div className="acciones">
                    <Boton onClick={() => accion("aceptar-detalle-reembolso", { reembolso: p, detalle: d })}>Aceptar</Boton>
                    <Boton onClick={() => setRechazo({ reembolso: p, detalle: d })}>Denegar reembolso</Boton>
                </div></div>
            </article>)}
            {!p.detalles?.length && <p className="estado-lista">No hay productos para mostrar.</p>}
        </div> : <Lineas detalles={p.detalles ?? []} textoAccion="Cancelar reembolso" accion={(d) => accion("cancelar-detalle-reembolso", { reembolso: p, detalle: d })} />}
        {rechazo && <MotivoRechazo contexto={rechazo} cerrar={() => setRechazo(null)} continuar={(datos) => accion("denegar-reembolso", datos)} />}
    </section>;
}
