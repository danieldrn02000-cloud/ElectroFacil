
import { Lineas } from "../../componentes/componentes.jsx";
export default function DetalleReembolso({
    seleccion: p,
    accion,
    personal = false,
}) {
return (
    <>
        <div className="dos-columnas">
            <div>
                <h1>Reembolso #{p.id}</h1>
                <p>Fecha de solicitud: {p.fecha}</p>
                <p>Motivo: {p.motivo}</p>
                    {personal && <p>Aprobado por: {p.aprobado}</p>}
            <p>Reembolsado en: {p.reembolsado}</p>
            </div>
            <div>
                {personal ? (
                    <>
                        <p>Estado del pedido: {p.estadoPedido || "—"}</p>
                        <p>Estado del pago: {p.pago}</p>
                        <p>Método de pago: {p.metodo}</p>
                        <div className="acciones">
                            <button onClick={() => accion("aceptar-reembolso", p)}>
                                aceptar reembolso
                            </button>
                            <button onClick={() => accion("denegar-reembolso", p)}>
                                denegar reembolso
                            </button>
                        </div>
                    </>
                ) : (
                    <>
                    <p>Estado del reembolso: {p.estado}</p>
                    <p>Total a reembolsar: ${p.total}</p>
                    </>
                )}
            </div>
        </div>
        <Lineas
            detalles={p.detalles}
            textoAccion={(i) =>
            personal
                ? i === 0
                ? "denegar reembolso"
                : "Solicitar reembolso"
                : "Cancelar reembolso"
            }
            accion={(d, i) =>
            accion(
                personal
                ? i === 0
                    ? "denegar-detalle-reembolso"
                    : "solicitar-reembolso"
                : "cancelar-detalle-reembolso",
                { reembolso: p, detalle: d },
            )
            }
        />
    </>
);
}
